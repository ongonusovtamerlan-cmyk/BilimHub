from html import escape
from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from services.group_service import list_groups, create_group
from services.auth_service import get_role
from utils.security import require_login, get_csrf, check_csrf
from utils.rendering import render_page

router = APIRouter()


@router.get("/groups")
def groups_page(request: Request):
    if "user_id" not in request.session:
        return RedirectResponse("/login")

    user_id = require_login(request)
    groups = list_groups(user_id)
    form = ""

    if get_role(user_id) == "teacher":
        form = f"""
            <section class="card form-page">
                <h2>Создать группу</h2>
                <form method="post" action="/groups">
                    <input type="hidden" name="csrf_token"
                           value="{escape(get_csrf(request))}">
                    <input name="name" placeholder="Название группы"
                           maxlength="100" required>
                    <textarea name="description"
                              placeholder="Описание" maxlength="1000"></textarea>
                    <button>Создать группу</button>
                </form>
            </section>
        """

    cards = ""
    for group_id, name, description, owner_id, created_at in groups:
        cards += f"""
            <article class="card">
                <h2>{escape(name)}</h2>
                <p>{escape(description or "")}</p>
                <span class="role">
                    {"Создатель" if owner_id == user_id else "Участник"}
                </span>
            </article>
        """

    return render_page(
        "groups.html",
        form=form,
        cards=cards or "<p>У вас пока нет учебных групп.</p>"
    )


@router.post("/groups")
def add_group(request: Request, name: str = Form(...),
              description: str = Form(""), csrf_token: str = Form(...)):
    user_id = require_login(request)
    check_csrf(request, csrf_token)
    create_group(user_id, name, description)
    return RedirectResponse("/groups", status_code=303)