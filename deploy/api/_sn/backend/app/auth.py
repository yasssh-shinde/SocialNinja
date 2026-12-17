from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import g, request

from .config import Config
from .errors import ApiError
from .models import Session, User


def make_token(user):
    now = datetime.now(timezone.utc)
    payload = {"sub": user.id, "iat": now, "exp": now + timedelta(hours=Config.JWT_HOURS)}
    return jwt.encode(payload, Config.SECRET_KEY, algorithm="HS256")


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            raise ApiError(401, "Please log in")
        try:
            data = jwt.decode(header[7:], Config.SECRET_KEY, algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            raise ApiError(401, "Your session has ended. Please log in again")
        except jwt.InvalidTokenError:
            raise ApiError(401, "Please log in")
        user = Session.get(User, data.get("sub"))
        if user is None:
            raise ApiError(401, "Please log in")
        g.user = user
        return fn(*args, **kwargs)

    return wrapper
