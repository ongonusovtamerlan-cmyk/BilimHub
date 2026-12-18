from html import escape
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse
from services.auth_service import get_profile
from utils.rendering import render_page
from utils.security import require_login, get_csrf

router = APIRouter()


@router.get("/profile")
def profile(request: Request):
    if "user_id" not in request.session:
        return RedirectResponse("/login")

    try:
        user = get_profile(require_login(request))
    except HTTPException as error:
        if error.status_code == 404:
            request.session.clear()
            return RedirectResponse("/login")
        raise

    username, role = user["username"], user["role"]
    date = user["created_at"]
    request.session.update(username=username, role=role)

    role_name = {
        "teacher": "Преподаватель",
        "student": "Ученик"
    }.get(role, "Пользователь")

    teacher_card = """
        <a href="/add_lecture" class="card">
            <h2>Добавить лекцию</h2>
            <p>Публикация учебных материалов</p>
        </a>
    """ if role == "teacher" else ""

    return render_page(
        "profile.html",
        username=escape(username),
        email=escape(user["email"]),
        role=escape(role_name),
        created_at=date.strftime("%d.%m.%Y") if date else "Не указана",
        avatar=escape(username[:1].upper()),
        teacher_card=teacher_card,
        csrf_token=escape(get_csrf(request))
    )


@router.get("/api/profile")
def profile_data(request: Request):
    user = get_profile(require_login(request))
    return {"username": user["username"], "role": user["role"]}
