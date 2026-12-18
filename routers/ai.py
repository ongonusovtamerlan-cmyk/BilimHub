from html import escape
from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from services.ai_service import ask_ai
from services.auth_service import get_profile
from utils.rendering import render_page
from utils.security import require_login, get_csrf, check_csrf

router = APIRouter()


@router.get("/ai")
def ai_page(request: Request):
    if "user_id" not in request.session:
        return RedirectResponse("/login")

    get_profile(request.session["user_id"])

    return render_page(
        "ai.html",
        question="",
        answer="Задайте вопрос по учебным материалам.",
        sources="",
        csrf_token=escape(get_csrf(request))
    )


@router.post("/ai")
def ai_answer(
    request: Request,
    question: str = Form(...),
    csrf_token: str = Form(...)
):
    user_id = require_login(request)

    get_profile(user_id)

    check_csrf(request, csrf_token)

    answer, sources = ask_ai(question)

    source_html = ""

    if sources:
        source_html = "<h3>Найденные учебные материалы</h3>"

        for lecture_id, title in sources:
            source_html += (
                f'<a href="/lecture/{lecture_id}">'
                f'{escape(title)}</a>'
            )

    return render_page(
        "ai.html",
        question=escape(question),
        answer=escape(answer),
        sources=source_html,
        csrf_token=escape(get_csrf(request))
    )