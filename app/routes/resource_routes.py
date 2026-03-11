"""Demo protected resources to showcase the RBAC system."""

from flask import Blueprint, jsonify

from app.auth import login_required, permission_required

resource_bp = Blueprint("resources", __name__)

# ---- Articles (demo resource) ----

ARTICLES = [
    {"id": 1, "title": "Introduction to Flask", "body": "Flask is a lightweight WSGI web framework..."},
    {"id": 2, "title": "Understanding RBAC", "body": "Role-Based Access Control assigns permissions to roles..."},
    {"id": 3, "title": "JWT Authentication", "body": "JSON Web Tokens provide stateless authentication..."},
]


@resource_bp.route("/articles", methods=["GET"])
@login_required
@permission_required("articles", "read")
def list_articles():
    return jsonify({"articles": ARTICLES}), 200


@resource_bp.route("/articles", methods=["POST"])
@login_required
@permission_required("articles", "create")
def create_article():
    return jsonify({"message": "Article created (demo)"}), 201


@resource_bp.route("/articles/<int:article_id>", methods=["PUT"])
@login_required
@permission_required("articles", "update")
def update_article(article_id):
    return jsonify({"message": f"Article {article_id} updated (demo)"}), 200


@resource_bp.route("/articles/<int:article_id>", methods=["DELETE"])
@login_required
@permission_required("articles", "delete")
def delete_article(article_id):
    return jsonify({"message": f"Article {article_id} deleted (demo)"}), 200


# ---- Reports (demo resource — admin only) ----

@resource_bp.route("/reports", methods=["GET"])
@login_required
@permission_required("reports", "read")
def list_reports():
    reports = [
        {"id": 1, "title": "Monthly active users", "value": 1234},
        {"id": 2, "title": "Revenue Q1", "value": 56789},
    ]
    return jsonify({"reports": reports}), 200
