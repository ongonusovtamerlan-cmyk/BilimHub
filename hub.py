from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import PlainTextResponse
from starlette.middleware.sessions import SessionMiddleware
from config import SECRET_KEY, STATIC_DIR
from database import get_connection
from routers import auth, profile, lectures, ai, groups, chat
from utils.rendering import render_page

app = FastAPI(title="BilimHub")
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY, same_site="lax")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

for module in (auth, profile, lectures, ai, groups, chat):
    app.include_router(module.router)


@app.get("/")
def index():
    return render_page("index.html")


@app.get("/check_db")
def check_db():
    try:
        conn = get_connection()
        conn.close()
        return PlainTextResponse("PostgreSQL успешно подключён!")
    except Exception:
        return PlainTextResponse(
            "Ошибка подключения к PostgreSQL", status_code=503
        )
