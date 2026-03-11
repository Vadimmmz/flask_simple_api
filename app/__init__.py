from flask import Flask, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
limiter = Limiter(key_func=get_remote_address, default_limits=["200 per day"])


def create_app():
    app = Flask(__name__)
    app.config.from_object("config.Config")

    db.init_app(app)
    limiter.init_app(app)

    from app.routes.auth_routes import auth_bp
    from app.routes.user_routes import user_bp
    from app.routes.resource_routes import resource_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(user_bp, url_prefix="/api/users")
    app.register_blueprint(resource_bp, url_prefix="/api/resources")

    @app.route("/")
    def index():
        return jsonify({
            "message": "Auth & RBAC API",
            "endpoints": {
                "POST /api/auth/register": "Register a new user",
                "POST /api/auth/login": "Login (returns JWT token)",
                "POST /api/auth/logout": "Logout (revoke token)",
                "GET /api/users/me": "Get current user profile",
                "PATCH /api/users/me": "Update profile",
                "DELETE /api/users/me": "Soft-delete account",
                "GET /api/users/": "List all users (admin only)",
                "GET /api/resources/articles": "List articles",
                "POST /api/resources/articles": "Create article",
                "PUT /api/resources/articles/<id>": "Update article",
                "DELETE /api/resources/articles/<id>": "Delete article",
                "GET /api/resources/reports": "View reports",
            }
        })

    with app.app_context():
        from app import models  # noqa: F401

        db.create_all()

    return app

