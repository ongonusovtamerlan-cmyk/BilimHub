from html import escape
from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from services import group_service as service
from services.auth_service import get_role
from utils.security import require_login, get_csrf, check_csrf
from utils.rendering import render_page

router = APIRouter()


@router.get("/groups")
def groups_page(request: Request):
    if "user_id" not in request.session:
        return RedirectResponse("/login")

    user_id = require_login(request)
    groups = service.list_groups(user_id)
    role = get_role(user_id)
    csrf = escape(get_csrf(request))
    form, cards = "", ""

    if role == "teacher":
        form = f"""
            <section class="card form-page">
                <h2>Создать группу</h2>
                <form method="post" action="/groups">
                    <input type="hidden" name="csrf_token" value="{csrf}">
                    <input name="name" placeholder="Название группы"
                           maxlength="100" required>
                    <textarea name="description" placeholder="Описание"
                              maxlength="1000"></textarea>
                    <button>Создать группу</button>
                </form>
            </section>
        """

    for group_id, name, description, owner_id, created_at in groups:
        actions = ""
        if owner_id == user_id and role == "teacher":
            actions = f"""
                <form method="post" action="/groups/{group_id}/invite">
                    <input type="hidden" name="csrf_token" value="{csrf}">
                    <input type="email" name="email"
                           placeholder="Почта ученика" required>
                    <button>Пригласить ученика</button>
                </form>
                <h3>Заявки на вступление</h3>
            """

            requests = service.list_requests(user_id, group_id)

            for invitation_id, username in requests:
                actions += f"""
                    <form method="post"
                          action="/groups/{group_id}/approve/{invitation_id}">
                        <input type="hidden" name="csrf_token" value="{csrf}">
                        <p>{escape(username)}</p>
                        <button>Подтвердить заявку</button>
                    </form>
                """

            if not requests:
                actions += "<p>Новых заявок нет</p>"

        cards += f"""
            <article class="card">
                <h2>{escape(name)}</h2>
                <p>{escape(description or "")}</p>
                <span class="role">
                    {"Создатель" if owner_id == user_id else "Участник"}
                </span>
                <p><a href="/groups/{group_id}/chat" class="button">Открыть чат</a></p>{actions}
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
    service.create_group(user_id, name, description)
    return RedirectResponse("/groups", status_code=303)


@router.post("/groups/{group_id}/invite")
def invite(request: Request, group_id: int,
           email: str = Form(...), csrf_token: str = Form(...)):
    user_id = require_login(request)
    check_csrf(request, csrf_token)
    token = service.invite_student(user_id, group_id, email)
    link = str(request.url_for("invitation_page", token=token))

    return render_page(
        "invitation.html",
        title="Приглашение создано",
        content=f"""
            <p>Передайте ссылку ученику:</p>
            <textarea readonly>{escape(link)}</textarea>
            <p>Ссылка действует 24 часа.</p>
        """
    )


@router.get("/invite/{token}")
def invitation_page(request: Request, token: str):
    user_id = require_login(request)
    service.check_invitation(user_id, token)
    csrf = escape(get_csrf(request))

    return render_page(
        "invitation.html",
        title="Приглашение в группу",
        content=f"""
            <form method="post" action="/invite/{escape(token)}">
                <input type="hidden" name="csrf_token" value="{csrf}">
                <button>Отправить заявку</button>
            </form>
        """
    )


@router.post("/invite/{token}")
def join_group(request: Request, token: str, csrf_token: str = Form(...)):
    user_id = require_login(request)
    check_csrf(request, csrf_token)
    service.send_request(user_id, token)

    return render_page(
        "invitation.html",
        title="Заявка отправлена",
        content="<p>Ожидайте подтверждения преподавателя.</p>"
    )


@router.post("/groups/{group_id}/approve/{invitation_id}")
def approve(request: Request, group_id: int, invitation_id: int,
            csrf_token: str = Form(...)):
    user_id = require_login(request)
    check_csrf(request, csrf_token)
    service.accept_request(user_id, group_id, invitation_id)
    return RedirectResponse("/groups", status_code=303)

