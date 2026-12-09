from html import escape
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse
from services.auth_service import get_profile
from utils.rendering import render_page
from utils.security import require_login

router = APIRouter()


@router.get("/profile")
def profile(request: Request):
    if "user_id" not in request.session:
        return RedirectResponse("/login")

    try:
        user = get_profile(request.session["user_id"])

    except HTTPException as error:
        if error.status_code == 404:
            request.session.clear()
            return RedirectResponse("/login")

        raise

    username = user["username"]
    email = user["email"]
    role = user["role"]

    created_at = (
        user["created_at"].strftime("%d.%m.%Y")
        if user["created_at"] else "Не указана"
    )

    request.session["username"] = username
    request.session["role"] = role

    role_name = {
        "teacher": "Преподаватель",
        "student": "Ученик"
    }.get(role, "Пользователь")

    teacher_card = ""

    if role == "teacher":
        teacher_card = """
            <a href="/add_lecture" class="card">
                <h2>Добавить лекцию</h2>
                <p>Публикация учебных материалов</p>
            </a>
        """

    return render_page(
        "profile.html",
        username=escape(username),
        email=escape(email),
        role=escape(role_name),
        created_at=escape(created_at),
        avatar=escape(username[:1].upper()),
        teacher_card=teacher_card
    )


@router.get("/api/profile")
def profile_data(request: Request):
    user_id = require_login(request)

    user = get_profile(user_id)

    return {
        "username": user["username"],
        "role": user["role"]
    }