from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from services.auth_service import register_user, authenticate_user
from utils.security import get_csrf, check_csrf
from utils.rendering import render_page

router = APIRouter()


@router.get("/register")
def register_page(request: Request):
    return render_page("register.html", csrf_token=get_csrf(request))


@router.post("/register")
def register(request: Request, username: str = Form(...),
             email: str = Form(...), password: str = Form(...),
             csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    register_user(username, email, password)
    return RedirectResponse("/login", status_code=303)


@router.get("/login")
def login_page(request: Request):
    return render_page("login.html", csrf_token=get_csrf(request))


@router.post("/login")
def login(request: Request, email: str = Form(...),
          password: str = Form(...), csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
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
def logout(request: Request, csrf_token: str = Form(...)):
    check_csrf(request, csrf_token)
    request.session.clear()
    return RedirectResponse("/login", status_code=303)
