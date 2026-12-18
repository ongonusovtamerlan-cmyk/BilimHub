from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, PlainTextResponse
from starlette.middleware.sessions import SessionMiddleware
from config import SECRET_KEY, STATIC_DIR, TEMPLATES_DIR
from database import get_connection
from routers import auth, profile, lectures, ai, groups, chat

app = FastAPI(title="BilimHub")

app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    same_site="lax"
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(lectures.router)
app.include_router(ai.router)
app.include_router(groups.router)
app.include_router(chat.router)


@app.get("/")
def index():
    return FileResponse(TEMPLATES_DIR / "index.html")


@app.get("/check_db")
def check_db():
    try:
        conn = get_connection()
        conn.close()
        return PlainTextResponse("PostgreSQL успешно подключён!")
    except Exception:
        return PlainTextResponse(
            "Ошибка подключения к PostgreSQL",
            status_code=503
        )
