"""
    Custom authentication & authorization helpers (JWT + RBAC).

"""

import uuid
from datetime import datetime, timedelta, timezone
from functools import wraps
import re
import bcrypt
import jwt
from flask import current_app, jsonify, request
from app import db
from app.models import Permission, Resource, TokenBlocklist, User


# --------------- password helpers ---------------

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def check_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())


# --------------- validation helpers ---------------

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")


def validate_email(email: str) -> bool:
    return bool(EMAIL_REGEX.match(email))


# --------------- JWT helpers ---------------

def create_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(seconds=current_app.config["JWT_ACCESS_TOKEN_EXPIRES"]),
        "jti": str(uuid.uuid4()),
    }
    return jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")


def decode_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(
            token, current_app.config["SECRET_KEY"], algorithms=["HS256"]
        )
        # Check blocklist
        if TokenBlocklist.query.filter_by(jti=payload["jti"]).first():
            return None
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


# --------------- decorators ---------------

def login_required(f):
    """Ensures the request comes from an authenticated, active user.

    Sets ``request.current_user`` on success; returns 401 otherwise.
    """

    @wraps(f)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Authorization header missing or invalid"}), 401

        token = auth_header.split(" ", 1)[1]
        payload = decode_token(token)
        if payload is None:
            return jsonify({"error": "Invalid or expired token"}), 401

        user = db.session.get(User, int(payload["sub"]))
        if user is None or not user.is_active:
            return jsonify({"error": "User not found or deactivated"}), 401

        request.current_user = user
        request.token_payload = payload
        return f(*args, **kwargs)

    return wrapper


def permission_required(resource_name: str, action: str):
    """Checks that the current user has *action* permission on *resource_name*.

    Must be applied **after** ``@login_required``.
    Returns 403 if the user lacks the required permission.
    """

    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            user: User = request.current_user
            resource = Resource.query.filter_by(name=resource_name).first()
            if resource is None:
                return jsonify({"error": "Resource not configured"}), 403

            user_role_ids = [r.id for r in user.roles]
            if not user_role_ids:
                return jsonify({"error": "Forbidden"}), 403

            has = Permission.query.filter(
                Permission.role_id.in_(user_role_ids),
                Permission.resource_id == resource.id,
                Permission.action == action,
            ).first()

            if has is None:
                return jsonify({"error": "Forbidden"}), 403

            return f(*args, **kwargs)

        return wrapper

    return decorator

