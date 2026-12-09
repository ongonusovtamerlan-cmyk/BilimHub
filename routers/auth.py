from fastapi import APIRouter, Request, Form
from fastapi.responses import FileResponse, RedirectResponse
from config import TEMPLATES_DIR
from services.auth_service import register_user, authenticate_user
from utils.security import get_csrf

router = APIRouter()


@router.get("/register")
def register_page():
    return FileResponse(TEMPLATES_DIR / "register.html")


@router.post("/register")
def register(
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...)
):
    register_user(username, email, password)

    return RedirectResponse("/login", status_code=303)


@router.get("/login")
def login_page():
    return FileResponse(TEMPLATES_DIR / "login.html")


@router.post("/login")
def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...)
):
    user = authenticate_user(email, password)

    request.session.clear()

    request.session["user_id"] = user["id"]
    request.session["username"] = user["username"]
    request.session["role"] = user["role"]

    get_csrf(request)

    return RedirectResponse("/profile", status_code=303)


@router.post("/logout")
def logout(request: Request):
    request.session.clear()

    return RedirectResponse("/login", status_code=303)