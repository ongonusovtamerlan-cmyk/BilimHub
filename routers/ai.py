from html import escape
from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from services.ai_service import ask_ai
from services.auth_service import get_profile
from services.ai_history_service import save_ai_history, get_ai_history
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

    lecture_id = sources[0][0] if sources else None

    if question.strip() and len(question.strip()) <= 1000:
        save_ai_history(
            user_id,
            question.strip(),
            answer,
            lecture_id
        )

    source_html = ""

    if sources:
        source_html = "<h3>Найденные учебные материалы</h3>"

        for source_id, title in sources:
            source_html += (
                f'<a href="/lecture/{source_id}">'
                f'{escape(title)}</a>'
            )

    return render_page(
        "ai.html",
        question=escape(question),
        answer=escape(answer),
        sources=source_html,
        csrf_token=escape(get_csrf(request))
    )


@router.get("/ai/history")
def ai_history(request: Request):
    if "user_id" not in request.session:
        return RedirectResponse("/login")

    user_id = require_login(request)

    get_profile(user_id)

    history = get_ai_history(user_id)

    cards = ""

    for row in history:
        history_id, question, answer, created_at, lecture_id = row

        date = (
            created_at.strftime("%d.%m.%Y %H:%M")
            if created_at else ""
        )

        cards += f"""
        <article class="history-card">
            <span class="date">{escape(date)}</span>
            <h3>Ваш вопрос</h3>
            <p>{escape(question)}</p>
            <h3>Ответ AI-помощника</h3>
            <p>{escape(answer)}</p>
        </article>
        """

    if not cards:
        cards = "<p>История вопросов пока пуста.</p>"

    return render_page(
        "ai_history.html",
        cards=cards
    )