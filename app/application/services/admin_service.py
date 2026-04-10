from typing import cast
from uuid import UUID

from loguru import logger

from app.application.exceptions.permission import PermissionNotFoundException
from app.application.exceptions.role import (
    RoleAlreadyExistsException,
    RoleNotFoundException,
)
from app.application.schemas.permission import (
    ActionType,
    PermissionCreate,
    PermissionDetailResponse,
    PermissionResponse,
)
from app.application.schemas.role import RoleCreate, RoleResponse
from app.domain.repositories.permissions import IPermissionRepository
from app.domain.repositories.roles import IRoleRepository
from app.domain.repositories.users import IUserRepository


class AdminService:
    def __init__(
        self,
        user_repo: IUserRepository,
        role_repo: IRoleRepository,
        permission_repo: IPermissionRepository,
    ):
        """Сервис для управления ролями и правами доступа."""
        self.user_repo = user_repo
        self.role_repo = role_repo
        self.permission_repo = permission_repo

    async def get_all_roles(self) -> list[RoleResponse]:
        """Получить все роли."""
        roles = await self.role_repo.get_all()
        return [RoleResponse.model_validate(role) for role in roles]

    async def create_role(self, data: RoleCreate) -> RoleResponse:
        """Создать новую роль."""
        existing = await self.role_repo.get_by_name(data.role_name)
        if existing:
            logger.warning("Роль '{}' уже существует", data.role_name)
            raise RoleAlreadyExistsException(f"Role '{data.role_name}' already exists")
        role = await self.role_repo.create(role_name=data.role_name)
        return RoleResponse.model_validate(role)

    async def delete_role(self, role_id: UUID) -> None:
        """Удалить роль."""
        role = await self.role_repo.get_by_id(role_id)
        if not role:
            logger.warning("Роль '{}' не найдена ", role_id)
            raise RoleNotFoundException(f"Role '{role_id}'not found")
        await self.role_repo.delete(role)

    async def get_all_permissions(self) -> list[PermissionDetailResponse]:
        """Получить все права доступа."""
        permissions = await self.permission_repo.get_all()
        return [
            PermissionDetailResponse(
                id=permission.id,
                role_id=permission.role_id,
                resource_id=permission.resource_id,
                action=cast(ActionType, permission.action),
                role_name=permission.role.role_name,
                resource_name=permission.resource.resource_name,
            )
            for permission in permissions
        ]

    async def get_permissions_by_role(
        self, role_id: UUID
    ) -> list[PermissionDetailResponse]:
        """Получить права доступа для роли."""
        role = await self.role_repo.get_by_id(role_id)
        if not role:
            logger.warning("Роль '{}' не найдена ", role_id)
            raise RoleNotFoundException(f"Role '{role_id}'not found")
        permissions = await self.permission_repo.get_by_role(role_id)
        return [
            PermissionDetailResponse(
                id=permission.id,
                role_id=permission.role_id,
                resource_id=permission.resource_id,
                action=cast(ActionType, permission.action),
                role_name=permission.role.role_name,
                resource_name=permission.resource.resource_name,
            )
            for permission in permissions
        ]

    async def create_permission(self, data: PermissionCreate) -> PermissionResponse:
        """Создать новое право доступа."""
        role = await self.role_repo.get_by_id(data.role_id)
        if not role:
            logger.warning("Роль '{}' не найдена ", data.role_id)
            raise RoleNotFoundException(f"Role '{data.role_id}'not found")
        permission = await self.permission_repo.create(
            role_id=data.role_id,
            resource_id=data.resource_id,
            action=data.action,
        )
        return PermissionResponse.model_validate(permission)

    async def delete_permission(self, permission_id: UUID) -> None:
        """Удалить право доступа."""
        permission = await self.permission_repo.get_by_id(permission_id)
        if not permission:
            raise PermissionNotFoundException(f"Право {permission_id} не найдено")
        await self.permission_repo.delete(permission)
