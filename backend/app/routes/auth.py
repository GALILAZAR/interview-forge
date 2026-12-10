from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from app.dependencies.auth import DB, CurrentUser
from app.models import User
from app.schemas.requests import Register, Login
from app.core.security import hash_password, verify_password, issue_token

router = APIRouter(prefix="/auth", tags=["Authentication"])


def profile(user):
    return {"id": user.id, "email": user.email, "name": user.name, "picture": user.picture,
            "createdAt": user.createdAt, "lastLogin": user.lastLogin}


def auth_data(user):
    return {"success": True, "data": {"token": issue_token(user.id), "user": profile(user)}}


@router.post("/register", status_code=201)
def register(body: Register, db: DB):
    user = User(name=body.name, email=body.email.lower(), password=hash_password(body.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "An account with this email already exists.")
    return auth_data(user)


@router.post("/login")
def login(body: Login, db: DB):
    user = db.scalar(select(User).where(User.email == body.email.lower()))
    if not user or not verify_password(body.password, user.password):
        raise HTTPException(401, "Invalid email or password.")
    if user.password.startswith("$2"):
        user.password = hash_password(body.password)
    user.lastLogin = datetime.now(timezone.utc)
    db.commit()
    return auth_data(user)


@router.get("/me")
def me(user: CurrentUser):
    return {"success": True, "data": profile(user)}


@router.post("/logout")
def logout(user: CurrentUser):
    return {"success": True, "data": {"message": "Logged out successfully"}}
