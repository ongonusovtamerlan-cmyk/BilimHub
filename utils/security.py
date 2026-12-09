from secrets import token_urlsafe, compare_digest
from pwdlib import PasswordHash
from fastapi import HTTPException

password_hasher = PasswordHash.recommended()


def hash_password(password):
    return password_hasher.hash(password)


def verify_password(password, password_hash):
    return password_hasher.verify(password, password_hash)


def get_csrf(request):
    if "csrf_token" not in request.session:
        request.session["csrf_token"] = token_urlsafe(32)

    return request.session["csrf_token"]


def check_csrf(request, csrf_token):
    token = request.session.get("csrf_token", "")

    if not token or not compare_digest(
        token.encode(), csrf_token.encode()
    ):
        raise HTTPException(403, "Недействительный запрос")


def require_login(request):
    if "user_id" not in request.session:
        raise HTTPException(401, "Войдите в аккаунт")

    return request.session["user_id"]