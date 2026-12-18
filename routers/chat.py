from html import escape
from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from services.chat_service import get_chat, send_message
from utils.security import require_login, get_csrf, check_csrf
from utils.rendering import render_page

router = APIRouter()


@router.get("/groups/{group_id}/chat")
def chat_page(request: Request, group_id: int):
    if "user_id" not in request.session:
        return RedirectResponse("/login")

    user_id = require_login(request)
    group, messages = get_chat(user_id, group_id)
    cards = ""

    for username, content, created_at in messages:
        date = created_at.strftime("%d.%m.%Y %H:%M") if created_at else ""
        cards += f"""
            <article class="history-card">
                <strong>{escape(username)}</strong>
                <span class="date">{date}</span>
                <p>{escape(content)}</p>
            </article>
        """

    return render_page(
        "chat.html",
        group_id=group_id,
        name=escape(group[1]),
        messages=cards or "<p>Сообщений пока нет</p>",
        csrf_token=escape(get_csrf(request))
    )


@router.post("/groups/{group_id}/chat")
def add_message(request: Request, group_id: int,
                content: str = Form(...), csrf_token: str = Form(...)):
    user_id = require_login(request)
    check_csrf(request, csrf_token)
    send_message(user_id, group_id, content)
    return RedirectResponse(f"/groups/{group_id}/chat", status_code=303)
