from contextlib import contextmanager, closing
from io import BytesIO
from uuid import uuid4
from pypdf import PdfReader
from fastapi import HTTPException
from database import get_connection
from config import UPLOAD_DIR, ALLOWED_SUBJECTS, MAX_FILE_SIZE
from repositories import lecture_repository, user_repository


@contextmanager
def db_cursor():
    with closing(get_connection()) as conn:
        with conn:
            with conn.cursor() as cursor:
                yield cursor


def validate_subject(subject_id):
    if subject_id not in ALLOWED_SUBJECTS:
        raise HTTPException(400, "Неверный предмет")


def require_teacher(cursor, user_id):
    if user_repository.get_user_role(cursor, user_id) != "teacher":
        raise HTTPException(403, "Только для преподавателей")


def ensure_teacher(user_id):
    with db_cursor() as cursor:
        require_teacher(cursor, user_id)


def require_user(cursor, user_id):
    role = user_repository.get_user_role(cursor, user_id)
    if role is None:
        raise HTTPException(401, "Войдите в аккаунт")
    return role


def list_lectures(user_id, subject_id="", search=""):
    if subject_id and subject_id not in ("4", "8"):
        raise HTTPException(400, "Неверный предмет")

    with db_cursor() as cursor:
        require_user(cursor, user_id)
        rows = lecture_repository.get_lectures(cursor, subject_id, search)
        return [
            {"id": row[0], "title": row[1], "subject": row[2]}
            for row in rows
        ]


def get_lecture(user_id, lecture_id):
    with db_cursor() as cursor:
        role = require_user(cursor, user_id)
        row = lecture_repository.get_lecture_by_id(cursor, lecture_id)

        if row is None:
            raise HTTPException(404, "Лекция не найдена")

        return {
            "title": row[0],
            "content": row[1],
            "subject": row[2],
            "author": row[3],
            "file_url": f"/pdf/{lecture_id}" if row[4] else None,
            "download_url": f"/download/{lecture_id}" if row[4] else None,
            "can_edit": role == "teacher" and row[5] == user_id
        }


def read_pdf(file):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Загрузите PDF-файл")

    data = file.file.read(MAX_FILE_SIZE + 1)

    if len(data) > MAX_FILE_SIZE:
        raise HTTPException(400, "Файл больше 10 МБ")

    if not data.startswith(b"%PDF-"):
        raise HTTPException(400, "Некорректный PDF")

    try:
        reader = PdfReader(BytesIO(data))
        if reader.is_encrypted:
            raise HTTPException(400, "PDF защищён паролем")

        text = "\n\n".join(
            page.extract_text(extraction_mode="layout") or ""
            for page in reader.pages
        )
        return data, text.replace("\x00", "")

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(400, "Не удалось прочитать PDF")


def create_lecture(user_id, subject_id, title, content, file=None):
    saved_file = None
    file_path = None

    try:
        validate_subject(subject_id)
        title, content = title.strip(), content.strip()

        if not title or len(title) > 200:
            raise HTTPException(400, "Некорректное название лекции")

        with db_cursor() as cursor:
            require_teacher(cursor, user_id)

            if file and file.filename:
                data, text = read_pdf(file)
                content = (content + "\n\n" + text).strip()
                file_path = uuid4().hex + ".pdf"
                saved_file = UPLOAD_DIR / file_path
                saved_file.write_bytes(data)

            if not content and not file_path:
                raise HTTPException(400, "Добавьте текст или PDF")

            lecture_repository.create_lecture(
                cursor, subject_id, user_id, title, content, file_path
            )

    except Exception:
        if saved_file:
            saved_file.unlink(missing_ok=True)
        raise
    finally:
        if file:
            file.file.close()


def owned_lecture(cursor, user_id, lecture_id):
    row = lecture_repository.get_owned_lecture(cursor, lecture_id, user_id)
    if row is None:
        raise HTTPException(403, "Доступ запрещён")
    return row


def get_owned_lecture(user_id, lecture_id):
    with db_cursor() as cursor:
        row = owned_lecture(cursor, user_id, lecture_id)
        return {
            "title": row[0],
            "content": row[1] or "",
            "subject_id": row[2],
            "file_path": row[3]
        }


def edit_lecture(user_id, lecture_id, title, subject_id, content):
    validate_subject(subject_id)
    title, content = title.strip(), content.strip()

    if not title or len(title) > 200:
        raise HTTPException(400, "Некорректное название лекции")

    with db_cursor() as cursor:
        row = owned_lecture(cursor, user_id, lecture_id)

        if not content and not row[3]:
            raise HTTPException(400, "Введите содержание лекции")

        lecture_repository.update_lecture(
            cursor, lecture_id, user_id, title, subject_id, content
        )


def delete_lecture(user_id, lecture_id):
    with db_cursor() as cursor:
        row = owned_lecture(cursor, user_id, lecture_id)
        lecture_repository.delete_lecture(cursor, lecture_id, user_id)

    if row[3]:
        path = (UPLOAD_DIR / row[3]).resolve()
        if path.parent == UPLOAD_DIR.resolve():
            try:
                path.unlink(missing_ok=True)
            except OSError:
                print("Не удалось удалить PDF")


def get_pdf_path(user_id, lecture_id):
    with db_cursor() as cursor:
        require_user(cursor, user_id)
        row = lecture_repository.get_lecture_file(cursor, lecture_id)

    if not row or not row[0]:
        raise HTTPException(404, "Файл не найден")

    path = (UPLOAD_DIR / row[0]).resolve()

    if path.parent != UPLOAD_DIR.resolve() or not path.is_file():
        raise HTTPException(404, "Файл не найден")

    return path