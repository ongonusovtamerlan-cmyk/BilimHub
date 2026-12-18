from string import Template
from fastapi.responses import HTMLResponse
from config import TEMPLATES_DIR

TITLES = {
    "index.html": "BilimHub",
    "login.html": "Вход",
    "register.html": "Регистрация",
    "profile.html": "Личный кабинет",
    "lectures.html": "Библиотека лекций",
    "add_lecture.html": "Добавление лекции",
    "edit_lecture.html": "Редактирование лекции",
    "ai.html": "AI-помощник",
    "ai_history.html": "История AI",
    "groups.html": "Учебные группы",
    "chat.html": "Групповой чат"
}

NO_HEADER = {
    "login.html", "register.html", "invitation.html",
    "add_lecture.html", "edit_lecture.html"
}

WITH_FOOTER = {
    "index.html", "profile.html", "lecture.html", "lectures.html"
}


def load_template(filename):
    return Template(
        (TEMPLATES_DIR / filename).read_text(encoding="utf-8-sig")
    )


def render_page(filename, **values):
    body = load_template(filename).substitute(**values)
    title = TITLES.get(filename, values.get("title", "BilimHub"))
    header = "" if filename in NO_HEADER else load_template("header.html").template
    footer = ""

    if filename in WITH_FOOTER:
        footer = "<footer>BilimHub — образовательная платформа</footer>"

    html = load_template("base.html").substitute(
        page_title=title,
        body_attributes='class="home"' if filename == "index.html" else "",
        header=header,
        body=body,
        footer=footer
    )

    return HTMLResponse(html, headers={"Cache-Control": "no-store"})
