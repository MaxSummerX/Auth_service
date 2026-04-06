from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.models.role import Role
from app.domain.models.user import User
from app.domain.repositories.roles import IRoleRepository


class RoleHasUsersError(Exception):
    """Нельзя удалить роль с пользователями."""

    pass


class RoleSQLAlchemyRepository(IRoleRepository):
    """SQLAlchemy реализация репозитория ролей."""

    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_by_id(self, role_id: UUID) -> Role | None:
        """Получить роль по ID."""
        result: Role | None = await self._db.scalar(
            select(Role).where(Role.id == role_id)
        )
        return result

    async def get_by_name(self, role_name: str) -> Role | None:
        """Получить роль по имени."""
        result: Role | None = await self._db.scalar(
            select(Role).where(Role.role_name == role_name)
        )
        return result

    async def get_all(self) -> Sequence[Role]:
        """Получить все роли."""
        result = await self._db.scalars(select(Role))
        return result.all()

    async def create(self, role_name: str) -> Role:
        """Создать новую роль."""
        role = Role(role_name=role_name)
        self._db.add(role)
        await self._db.commit()
        await self._db.refresh(role)
        return role

    async def delete(self, role: Role) -> None:
        """Удалить роль если у неё нет пользователей."""
        if await self._role_has_users(role):
            raise RoleHasUsersError("Role has assigned users")
        await self._db.delete(role)
        await self._db.commit()

    async def _role_has_users(self, role: Role) -> bool:
        """Проверить есть ли у роли пользователи."""
        count = await self._db.scalar(
            select(func.count()).select_from(User).where(User.role_id == role.id)
        )
        return (count or 0) > 0
