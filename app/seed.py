"""Populate the database with test roles, resources, permissions, and users."""

from app import db
from app.auth import hash_password
from app.models import Permission, Resource, Role, User


def seed():
    # Skip if data already exists
    if Role.query.first():
        print("Database already seeded — skipping.")
        return

    # --- Roles ---
    admin_role = Role(name="admin", description="Full access to all resources")
    moderator_role = Role(name="moderator", description="Can manage articles")
    user_role = Role(name="user", description="Basic read access")

    db.session.add_all([admin_role, moderator_role, user_role])
    db.session.flush()

    # --- Resources ---
    articles_res = Resource(name="articles", description="Articles / blog posts")
    reports_res = Resource(name="reports", description="Analytics reports")
    users_res = Resource(name="users", description="User management")

    db.session.add_all([articles_res, reports_res, users_res])
    db.session.flush()

    # --- Permissions ---
    permissions = [
        # admin — full access to everything
        Permission(role_id=admin_role.id, resource_id=articles_res.id, action="read"),
        Permission(role_id=admin_role.id, resource_id=articles_res.id, action="create"),
        Permission(role_id=admin_role.id, resource_id=articles_res.id, action="update"),
        Permission(role_id=admin_role.id, resource_id=articles_res.id, action="delete"),
        Permission(role_id=admin_role.id, resource_id=reports_res.id, action="read"),
        Permission(role_id=admin_role.id, resource_id=users_res.id, action="read"),
        # moderator — CRUD articles, read reports
        Permission(role_id=moderator_role.id, resource_id=articles_res.id, action="read"),
        Permission(role_id=moderator_role.id, resource_id=articles_res.id, action="create"),
        Permission(role_id=moderator_role.id, resource_id=articles_res.id, action="update"),
        Permission(role_id=moderator_role.id, resource_id=articles_res.id, action="delete"),
        Permission(role_id=moderator_role.id, resource_id=reports_res.id, action="read"),
        # user — read articles only
        Permission(role_id=user_role.id, resource_id=articles_res.id, action="read"),
    ]

    db.session.add_all(permissions)
    db.session.flush()

    # --- Demo users ---
    admin_user = User(
        first_name="Admin",
        last_name="Adminov",
        patronymic="Adminovich",
        email="admin@example.com",
        password_hash=hash_password("admin123"),
    )
    admin_user.roles.append(admin_role)

    moderator_user = User(
        first_name="Moderator",
        last_name="Moderatorov",
        patronymic="Moderatorovich",
        email="moderator@example.com",
        password_hash=hash_password("moder123"),
    )
    moderator_user.roles.append(moderator_role)

    regular_user = User(
        first_name="Ivan",
        last_name="Ivanov",
        patronymic="Ivanovich",
        email="user@example.com",
        password_hash=hash_password("user1234"),
    )
    regular_user.roles.append(user_role)

    db.session.add_all([admin_user, moderator_user, regular_user])
    db.session.commit()

    print("Database seeded successfully.")
    print("  admin@example.com / admin123  (role: admin)")
    print("  moderator@example.com / moder123  (role: moderator)")
    print("  user@example.com / user1234  (role: user)")
