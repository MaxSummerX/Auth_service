from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.domain.models.permission import RolePermission
from app.domain.models.resource import Resource
from app.domain.repositories.permissions import IPermissionRepository


class PermissionSQLAlchemyRepository(IPermissionRepository):
    """SQLAlchemy реализация репозитория прав доступа."""

    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_by_id(self, permission_id: UUID) -> RolePermission | None:
        """Получить право по ID."""
        result: RolePermission | None = await self._db.scalar(
            select(RolePermission)
            .options(
                selectinload(RolePermission.role),
                selectinload(RolePermission.resource),
            )
            .where(RolePermission.id == permission_id)
        )
        return result

    async def get_by_role(self, role_id: UUID) -> Sequence[RolePermission]:
        """Получить все права для роли."""
        result = await self._db.scalars(
            select(RolePermission)
            .where(RolePermission.role_id == role_id)
            .options(
                selectinload(RolePermission.role),
                selectinload(RolePermission.resource),
            )
        )
        return result.all()

    async def get_all(self) -> Sequence[RolePermission]:
        """Получить все права."""
        result = await self._db.scalars(
            select(RolePermission).options(
                selectinload(RolePermission.role),
                selectinload(RolePermission.resource),
            )
        )
        return result.all()

    async def create(
        self,
        role_id: UUID,
        resource_id: UUID,
        action: str,
    ) -> RolePermission:
        """Создать новое право доступа."""
        permission = RolePermission(
            role_id=role_id,
            resource_id=resource_id,
            action=action,
        )
        self._db.add(permission)
        await self._db.commit()
        await self._db.refresh(permission)
        return permission

    async def delete(self, permission: RolePermission) -> None:
        """Удалить право доступа."""
        await self._db.delete(permission)
        await self._db.commit()

    async def has_permission(
        self,
        role_id: UUID,
        resource_name: str,
        action: str,
    ) -> bool:
        """Проверить наличие права доступа."""
        result = await self._db.scalar(
            select(RolePermission)
            .join(Resource, RolePermission.resource_id == Resource.id)
            .where(
                RolePermission.role_id == role_id,
                Resource.resource_name == resource_name,
                RolePermission.action == action,
            )
        )
        return result is not None
