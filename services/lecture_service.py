from io import BytesIO
from uuid import uuid4
from pypdf import PdfReader
from fastapi import HTTPException
from database import get_connection
from config import UPLOAD_DIR, ALLOWED_SUBJECTS, MAX_FILE_SIZE
from repositories import lecture_repository, user_repository


def validate_subject(subject_id):
    if subject_id not in ALLOWED_SUBJECTS:
        raise HTTPException(400, "Неверный предмет")


def require_teacher(cursor, user_id):
    role = user_repository.get_user_role(cursor, user_id)

    if role != "teacher":
        raise HTTPException(403, "Только для преподавателей")


def ensure_teacher(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        require_teacher(cursor, user_id)

    finally:
        cursor.close()
        conn.close()


def list_lectures(user_id, subject_id="", search=""):
    if subject_id and subject_id not in ("4", "8"):
        raise HTTPException(400, "Неверный предмет")

    conn = get_connection()
    cursor = conn.cursor()

    try:
        if user_repository.get_user_role(cursor, user_id) is None:
            raise HTTPException(401, "Войдите в аккаунт")

        rows = lecture_repository.get_lectures(
            cursor,
            subject_id,
            search
        )

        return [
            {
                "id": row[0],
                "title": row[1],
                "subject": row[2]
            }
            for row in rows
        ]

    finally:
        cursor.close()
        conn.close()


def get_lecture(user_id, lecture_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        role = user_repository.get_user_role(cursor, user_id)

        if role is None:
            raise HTTPException(401, "Войдите в аккаунт")

        lecture = lecture_repository.get_lecture_by_id(
            cursor,
            lecture_id
        )

        if lecture is None:
            raise HTTPException(404, "Лекция не найдена")

        return {
            "title": lecture[0],
            "content": lecture[1],
            "subject": lecture[2],
            "author": lecture[3],
            "file_url": f"/pdf/{lecture_id}" if lecture[4] else None,
            "download_url": f"/download/{lecture_id}" if lecture[4] else None,
            "can_edit": role == "teacher" and lecture[5] == user_id
        }

    finally:
        cursor.close()
        conn.close()


def read_pdf(file):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Загрузите PDF-файл")

    file_data = file.file.read(MAX_FILE_SIZE + 1)

    if len(file_data) > MAX_FILE_SIZE:
        raise HTTPException(400, "Файл больше 10 МБ")

    if not file_data.startswith(b"%PDF-"):
        raise HTTPException(400, "Некорректный PDF")

    try:
        reader = PdfReader(BytesIO(file_data))

        if reader.is_encrypted:
            raise HTTPException(400, "PDF защищён паролем")

        text = "\n\n".join(
            page.extract_text(extraction_mode="layout") or ""
            for page in reader.pages
        )

        return file_data, text.replace("\x00", "")

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(400, "Не удалось прочитать PDF")


def create_lecture(user_id, subject_id, title, content, file=None):
    validate_subject(subject_id)

    title = title.strip()
    content = content.strip()

    if not title:
        raise HTTPException(400, "Введите название лекции")

    conn = get_connection()
    cursor = conn.cursor()

    file_path = None
    saved_file = None

    try:
        require_teacher(cursor, user_id)

        if file and file.filename:
            file_data, extracted_text = read_pdf(file)

            content = (content + "\n\n" + extracted_text).strip()

            file_path = uuid4().hex + ".pdf"
            saved_file = UPLOAD_DIR / file_path

            saved_file.write_bytes(file_data)

        if not content and not file_path:
            raise HTTPException(400, "Добавьте текст или PDF")

        lecture_repository.create_lecture(
            cursor,
            subject_id,
            user_id,
            title,
            content,
            file_path
        )

        conn.commit()

    except Exception:
        conn.rollback()

        if saved_file:
            saved_file.unlink(missing_ok=True)

        raise

    finally:
        cursor.close()
        conn.close()

        if file:
            file.file.close()


def get_owned_lecture(user_id, lecture_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        lecture = lecture_repository.get_owned_lecture(
            cursor,
            lecture_id,
            user_id
        )

        if lecture is None:
            raise HTTPException(403, "Доступ запрещён")

        return {
            "title": lecture[0],
            "content": lecture[1] or "",
            "subject_id": lecture[2],
            "file_path": lecture[3]
        }

    finally:
        cursor.close()
        conn.close()


def edit_lecture(user_id, lecture_id, title, subject_id, content):
    validate_subject(subject_id)

    title = title.strip()
    content = content.strip()

    if not title:
        raise HTTPException(400, "Введите название лекции")

    conn = get_connection()
    cursor = conn.cursor()

    try:
        lecture = lecture_repository.get_owned_lecture(
            cursor,
            lecture_id,
            user_id
        )

        if lecture is None:
            raise HTTPException(403, "Доступ запрещён")

        if not content and not lecture[3]:
            raise HTTPException(400, "Введите содержание лекции")

        lecture_repository.update_lecture(
            cursor,
            lecture_id,
            user_id,
            title,
            subject_id,
            content
        )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def delete_lecture(user_id, lecture_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        lecture = lecture_repository.get_owned_lecture(
            cursor,
            lecture_id,
            user_id
        )

        if lecture is None:
            raise HTTPException(403, "Доступ запрещён")

        lecture_repository.delete_lecture(
            cursor,
            lecture_id,
            user_id
        )

        conn.commit()

        if lecture[3]:
            path = (UPLOAD_DIR / lecture[3]).resolve()

            if path.parent == UPLOAD_DIR.resolve():
                try:
                    path.unlink(missing_ok=True)

                except OSError:
                    print("Не удалось удалить PDF")

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def get_pdf_path(user_id, lecture_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        if user_repository.get_user_role(cursor, user_id) is None:
            raise HTTPException(401, "Войдите в аккаунт")

        row = lecture_repository.get_lecture_file(
            cursor,
            lecture_id
        )

        if row is None or not row[0]:
            raise HTTPException(404, "Файл не найден")

        path = (UPLOAD_DIR / row[0]).resolve()

        if path.parent != UPLOAD_DIR.resolve():
            raise HTTPException(404, "Файл не найден")

        if not path.is_file():
            raise HTTPException(404, "Файл не найден")

        return path

    finally:
        cursor.close()
        conn.close()