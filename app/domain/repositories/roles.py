from abc import ABC, abstractmethod
from collections.abc import Sequence
from uuid import UUID

from app.domain.models.role import Role


class IRoleRepository(ABC):
    """Интерфейс репозитория для работы с ролями."""

    @abstractmethod
    async def get_by_id(self, role_id: UUID) -> Role | None:
        """
        Получить роль по ID.
        Args:
            role_id: Уникальный идентификатор роли
        Returns:
            Объект Role или None
        """
        pass

    @abstractmethod
    async def get_by_name(self, name: str) -> Role | None:
        """
        Получить роль по имени.
        Args:
            name: Название роли
        Returns:
            Объект Role или None
        """
        pass

    @abstractmethod
    async def get_all(self) -> Sequence[Role]:
        """
        Получить все роли.
        Returns:
            Последовательность объектов Role
        """
        pass

    @abstractmethod
    async def create(self, role_name: str) -> Role:
        """
        Создать новую роль.
        Args:
            role_name: Название роли
        Returns:
            Созданный объект Role
        """
        pass

    @abstractmethod
    async def delete(self, role: Role) -> None:
        """
        Удалить роль.
        Args:
            role: Объект Role для удаления
        Raises:
            RoleHasUsersError: Если у роли есть пользователи
        """
        pass
