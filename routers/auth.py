from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from services.auth_service import register_user, authenticate_user
from utils.security import get_csrf
from utils.rendering import render_page

router = APIRouter()


@router.get("/register")
def register_page():
    return render_page("register.html")


@router.post("/register")
def register(username: str = Form(...), email: str = Form(...),
             password: str = Form(...)):
    register_user(username, email, password)
    return RedirectResponse("/login", status_code=303)


@router.get("/login")
def login_page():
    return render_page("login.html")


@router.post("/login")
def login(request: Request, email: str = Form(...),
          password: str = Form(...)):
    user = authenticate_user(email, password)
    request.session.clear()
    request.session.update(
        user_id=user["id"],
        username=user["username"],
        role=user["role"]
    )
    get_csrf(request)
    return RedirectResponse("/profile", status_code=303)


@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=303)
