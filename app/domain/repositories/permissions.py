from abc import ABC, abstractmethod
from collections.abc import Sequence
from uuid import UUID

from app.domain.models.permission import RolePermission


class IPermissionRepository(ABC):
    """Интерфейс репозитория для работы с правами доступа."""

    @abstractmethod
    async def get_by_id(self, permission_id: UUID) -> RolePermission | None:
        """
        Получить право по ID.
        Args:
            permission_id: ID права доступа
        Returns:
            Объект RolePermission или None
        """
        pass

    @abstractmethod
    async def get_by_role(self, role_id: UUID) -> Sequence[RolePermission]:
        """
        Получить все права для роли.
        Args:
            role_id: ID роли
        Returns:
            Последовательность объектов RolePermission
        """
        pass

    @abstractmethod
    async def get_all(self) -> Sequence[RolePermission]:
        """
        Получить все права.
        Returns:
            Последовательность объектов RolePermission
        """
        pass

    @abstractmethod
    async def create(
        self,
        role_id: UUID,
        resource_id: UUID,
        action: str,
    ) -> RolePermission:
        """
        Создать новое право доступа.
        Args:
            role_id: ID роли
            resource_id: ID ресурса
            action: Действие ("read", "write", "delete")
        Returns:
            Созданный объект RolePermission
        """
        pass

    @abstractmethod
    async def delete(self, permission: RolePermission) -> None:
        """
        Удалить право доступа.
        Args:
            permission: Объект RolePermission для удаления
        """
        pass

    @abstractmethod
    async def has_permission(
        self,
        role_id: UUID,
        resource_name: str,
        action: str,
    ) -> bool:
        """
        Проверить наличие права доступа.
        Args:
            role_id: ID роли
            resource_name: Название ресурса ("documents", "reports")
            action: Действие ("read", "write", "delete")
        Returns:
            True если право есть, иначе False
        """
        pass
