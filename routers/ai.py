from html import escape
from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from services.ai_service import ask_ai
from services.auth_service import get_profile
from services.ai_history_service import save_ai_history, get_ai_history
from utils.rendering import render_page
from utils.security import require_login, get_csrf, check_csrf

router = APIRouter()


def render_ai(request, question="", answer="Задайте вопрос по учебным материалам.", sources=""):
    return render_page(
        "ai.html",
        question=escape(question),
        answer=escape(answer),
        sources=sources,
        csrf_token=escape(get_csrf(request))
    )


@router.get("/ai")
def ai_page(request: Request):
    if "user_id" not in request.session:
        return RedirectResponse("/login")
    get_profile(require_login(request))
    return render_ai(request)


@router.post("/ai")
def ai_answer(request: Request, question: str = Form(...),
              csrf_token: str = Form(...)):
    user_id = require_login(request)
    check_csrf(request, csrf_token)
    get_profile(user_id)
    question = question.strip()
    answer, sources = ask_ai(question)

    if question and len(question) <= 1000:
        lecture_id = sources[0][0] if sources else None
        save_ai_history(user_id, question, answer, lecture_id)

    source_html = ""
    if sources:
        source_html = "<h3>Найденные учебные материалы</h3>"
        source_html += "".join(
            f'<a href="/lecture/{source_id}">{escape(title)}</a>'
            for source_id, title in sources
        )

    return render_ai(request, question, answer, source_html)


@router.get("/ai/history")
def ai_history(request: Request):
    if "user_id" not in request.session:
        return RedirectResponse("/login")

    user_id = require_login(request)
    get_profile(user_id)
    cards = ""

    for _, question, answer, created_at, _ in get_ai_history(user_id):
        date = created_at.strftime("%d.%m.%Y %H:%M") if created_at else ""
        cards += f"""
            <article class="history-card">
                <span class="date">{escape(date)}</span>
                <h3>Ваш вопрос</h3>
                <p>{escape(question)}</p>
                <h3>Ответ AI-помощника</h3>
                <p>{escape(answer)}</p>
            </article>
        """

    return render_page(
        "ai_history.html",
        cards=cards or "<p>История вопросов пока пуста.</p>"
    )
