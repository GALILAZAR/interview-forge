from datetime import datetime, timedelta, timezone
from uuid import UUID
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
import bcrypt
import jwt
from app.core.config import get_settings

hasher = PasswordHasher()


def hash_password(password):
    return hasher.hash(password)


def verify_password(password, hashed):
    try:
        # Allow existing users from the previous PERN database to sign in.
        if hashed.startswith(("$2a$", "$2b$", "$2y$")):
            return bcrypt.checkpw(password.encode()[:72], hashed.encode())
        return hasher.verify(hashed, password)
    except (VerificationError, InvalidHashError, ValueError):
        return False


def issue_token(user_id):
    settings = get_settings()
    now = datetime.now(timezone.utc)
    return jwt.encode({"sub": str(user_id), "iat": now, "exp": now + timedelta(minutes=settings.jwt_expiry_minutes)},
                      settings.jwt_secret, algorithm="HS256")


def decode_token(token):
    claims = jwt.decode(token, get_settings().jwt_secret, algorithms=["HS256"], options={"require": ["sub", "exp"]})
    return UUID(claims["sub"])
