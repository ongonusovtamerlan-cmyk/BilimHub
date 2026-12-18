from html import escape
from fastapi import APIRouter, Request, Form, UploadFile, File
from fastapi.responses import FileResponse, RedirectResponse

from services import lecture_service
from services.auth_service import get_role
from utils.rendering import render_page
from utils.security import require_login, get_csrf, check_csrf

router = APIRouter()


@router.get("/lectures")
def lectures_page(request: Request, subject_id: str = "", search: str = ""):
    if "user_id" not in request.session:
        return RedirectResponse("/login")

    user_id = require_login(request)
    lectures = lecture_service.list_lectures(user_id, subject_id, search)
    add_button = ""

    if get_role(user_id) == "teacher":
        add_button = '<a class="button" href="/add_lecture">Добавить лекцию</a>'

    cards = ""
    for lecture in lectures:
        cards += f"""
            <article class="lecture-card">
                <h2>{escape(lecture["title"])}</h2>
                <p>{escape(lecture["subject"])}</p>
                <a href="/lecture/{lecture["id"]}">Читать лекцию</a>
            </article>
        """

    return render_page(
        "lectures.html",
        search=escape(search),
        all_selected="selected" if not subject_id else "",
        python_selected="selected" if subject_id == "4" else "",
        database_selected="selected" if subject_id == "8" else "",
        add_button=add_button,
        cards=cards or "<p>Лекции не найдены</p>"
    )


@router.get("/api/lectures")
def get_lectures(request: Request, subject_id: str = "", search: str = ""):
    return lecture_service.list_lectures(require_login(request), subject_id, search)


@router.get("/add_lecture")
def add_lecture_page(request: Request):
    if "user_id" not in request.session:
        return RedirectResponse("/login")
    lecture_service.ensure_teacher(require_login(request))
    return render_page("add_lecture.html", csrf_token=escape(get_csrf(request)))


@router.post("/add_lecture")
def add_lecture(request: Request, subject_id: int = Form(...),
                title: str = Form(...), content: str = Form(""),
                file: UploadFile | None = File(None), csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    lecture_service.create_lecture(
        require_login(request), subject_id, title, content, file
    )
    return RedirectResponse("/lectures", status_code=303)


@router.get("/api/lecture/{lecture_id}")
def get_lecture(request: Request, lecture_id: int):
    return lecture_service.get_lecture(require_login(request), lecture_id)


@router.get("/lecture/{lecture_id}")
def lecture_page(request: Request, lecture_id: int, view: str = "pdf"):
    if "user_id" not in request.session:
        return RedirectResponse("/login")

    lecture = lecture_service.get_lecture(require_login(request), lecture_id)
    buttons, teacher_actions = "", ""
    has_pdf = bool(lecture["file_url"])
    show_pdf = has_pdf and view != "text"

    if has_pdf:
        next_view = "text" if show_pdf else "pdf"
        label = "Показать текст" if show_pdf else "Показать PDF"
        buttons = f"""
            <a class="button" href="/download/{lecture_id}">Скачать PDF</a>
            <a class="button" href="/pdf/{lecture_id}" target="_blank"
               rel="noopener">Открыть PDF</a>
            <a class="button secondary"
               href="/lecture/{lecture_id}?view={next_view}">{label}</a>
        """

    if lecture["can_edit"]:
        teacher_actions = f"""
            <a class="button" href="/edit_lecture/{lecture_id}">Редактировать</a>
            <details>
                <summary class="button danger">Удалить лекцию</summary>
                <p>Подтвердите удаление лекции</p>
                <form method="post" action="/delete_lecture/{lecture_id}">
                    <input type="hidden" name="csrf_token"
                           value="{escape(get_csrf(request))}">
                    <button class="danger">Подтвердить удаление</button>
                </form>
            </details>
        """

    if show_pdf:
        viewer_title = "Оригинальный PDF-документ"
        viewer = f'<iframe src="/pdf/{lecture_id}" title="Просмотр PDF"></iframe>'
    else:
        viewer_title = "Содержание лекции"
        content = escape(lecture["content"] or "Текст лекции недоступен")
        viewer = f'<div id="content">{content}</div>'

    return render_page(
        "lecture.html",
        title=escape(lecture["title"]),
        subject=escape(lecture["subject"]),
        author=escape(lecture["author"]),
        buttons=buttons,
        teacher_actions=teacher_actions,
        viewer_title=viewer_title,
        viewer=viewer
    )


@router.get("/edit_lecture/{lecture_id}")
def edit_lecture_page(request: Request, lecture_id: int):
    if "user_id" not in request.session:
        return RedirectResponse("/login")

    lecture = lecture_service.get_owned_lecture(require_login(request), lecture_id)

    return render_page(
        "edit_lecture.html",
        lecture_id=lecture_id,
        title=escape(lecture["title"]),
        content=escape(lecture["content"]),
        python_selected="selected" if lecture["subject_id"] == 4 else "",
        database_selected="selected" if lecture["subject_id"] == 8 else "",
        csrf_token=escape(get_csrf(request))
    )


@router.post("/edit_lecture/{lecture_id}")
def edit_lecture(request: Request, lecture_id: int, title: str = Form(...),
                 subject_id: int = Form(...), content: str = Form(""),
                 csrf_token: str = Form(...)):
    user_id = require_login(request)
    check_csrf(request, csrf_token)
    lecture_service.edit_lecture(user_id, lecture_id, title, subject_id, content)
    return RedirectResponse(f"/lecture/{lecture_id}", status_code=303)


@router.post("/delete_lecture/{lecture_id}")
def delete_lecture(request: Request, lecture_id: int, csrf_token: str = Form(...)):
    user_id = require_login(request)
    check_csrf(request, csrf_token)
    lecture_service.delete_lecture(user_id, lecture_id)
    return RedirectResponse("/lectures", status_code=303)


def pdf_response(request, lecture_id, disposition):
    path = lecture_service.get_pdf_path(require_login(request), lecture_id)
    return FileResponse(
        path,
        media_type="application/pdf",
        filename=f"lecture_{lecture_id}.pdf",
        content_disposition_type=disposition
    )


@router.get("/pdf/{lecture_id}")
def view_pdf(request: Request, lecture_id: int):
    return pdf_response(request, lecture_id, "inline")


@router.get("/download/{lecture_id}")
def download_file(request: Request, lecture_id: int):
    return pdf_response(request, lecture_id, "attachment")
