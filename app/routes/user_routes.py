from datetime import datetime, timezone
from flask import Blueprint, jsonify, request
from app import db
from app.auth import check_password, hash_password, login_required, permission_required, validate_email
from app.models import TokenBlocklist, User

user_bp = Blueprint("users", __name__)


@user_bp.route("/me", methods=["GET"])
@login_required
def get_profile():
    return jsonify({"user": request.current_user.to_dict()}), 200


@user_bp.route("/me", methods=["PATCH"])
@login_required
def update_profile():
    user: User = request.current_user
    data = request.get_json(silent=True) or {}

    allowed = ("first_name", "last_name", "patronymic", "email", "password")
    for field in allowed:
        if field in data:
            if field == "password":
                current_pw = data.get("current_password")
                if not current_pw or not check_password(current_pw, user.password_hash):
                    return jsonify({"error": "Current password is incorrect"}), 403
                if len(data["password"]) < 6:
                    return jsonify({"error": "Password must be at least 6 characters"}), 400
                user.password_hash = hash_password(data["password"])
            elif field == "email":
                if not validate_email(data["email"]):
                    return jsonify({"error": "Invalid email format"}), 400
                existing = User.query.filter(User.email == data["email"], User.id != user.id).first()
                if existing:
                    return jsonify({"error": "Email already in use"}), 409
                user.email = data["email"]
            else:
                setattr(user, field, data[field])

    user.updated_at = datetime.now(timezone.utc)
    db.session.commit()
    return jsonify({"message": "Profile updated", "user": user.to_dict()}), 200


@user_bp.route("/me", methods=["DELETE"])
@login_required
def delete_account():
    """Soft-delete: deactivate user, revoke token, return 200."""
    user: User = request.current_user
    user.is_active = False
    user.updated_at = datetime.now(timezone.utc)

    # Revoke current token so the user is immediately logged out
    jti = request.token_payload["jti"]
    db.session.add(TokenBlocklist(jti=jti))
    db.session.commit()

    return jsonify({"message": "Account deactivated"}), 200


# --- Admin-only: list all users ---

@user_bp.route("/", methods=["GET"])
@login_required
@permission_required("users", "read")
def list_users():
    users = User.query.all()
    return jsonify({"users": [u.to_dict() for u in users]}), 200

