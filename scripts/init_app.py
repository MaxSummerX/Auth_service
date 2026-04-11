import asyncio
import os

from sqlalchemy import select

from app.domain.models.permission import RolePermission
from app.domain.models.resource import Resource
from app.domain.models.role import Role
from app.domain.models.user import User
from app.infrastructure.database.connection import async_session_maker
from app.infrastructure.security import hash_password


async def init_app() -> None:
    async with async_session_maker() as db:
        existing = await db.scalar(select(Role).where(Role.role_name == "admin"))
        if existing:
            print("!!! App already initialized, skipping !!!")
            return

        # Роли
        admin_role = Role(role_name="admin")
        user_role = Role(role_name="user")
        db.add_all([admin_role, user_role])
        await db.flush()

        # Ресурсы
        documents = Resource(resource_name="documents")
        tasks = Resource(resource_name="tasks")
        db.add_all([documents, tasks])
        await db.flush()

        # Права
        permissions = [
            # Admin
            RolePermission(
                role_id=admin_role.id, resource_id=documents.id, action="read"
            ),
            RolePermission(
                role_id=admin_role.id, resource_id=documents.id, action="write"
            ),
            RolePermission(
                role_id=admin_role.id, resource_id=documents.id, action="delete"
            ),
            RolePermission(role_id=admin_role.id, resource_id=tasks.id, action="read"),
            RolePermission(role_id=admin_role.id, resource_id=tasks.id, action="write"),
            RolePermission(
                role_id=admin_role.id, resource_id=tasks.id, action="delete"
            ),
            # User
            RolePermission(
                role_id=user_role.id, resource_id=documents.id, action="read"
            ),
            RolePermission(role_id=user_role.id, resource_id=tasks.id, action="read"),
        ]
        db.add_all(permissions)

        # 4. Первый админ
        admin_email = os.getenv("ADMIN_EMAIL", "admin@example.com")
        admin_password = os.getenv("ADMIN_PASSWORD", "admin123")

        admin = User(
            email=admin_email,
            password_hash=hash_password(admin_password),
            first_name="Admin",
            last_name="Super",
            patronymic="",
            role=admin_role,
        )
        db.add(admin)

        await db.commit()
        print("Application initialized!")
        print(f"   Admin: {admin_email}")
        print(f"   Password: {admin_password}")


if __name__ == "__main__":
    asyncio.run(init_app())
