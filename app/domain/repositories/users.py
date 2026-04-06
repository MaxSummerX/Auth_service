from abc import ABC, abstractmethod
from collections.abc import Sequence
from uuid import UUID

from app.domain.models.user import User


class IUserRepository(ABC):
    """Интерфейс репозиторий для работы пользователеми."""

    @abstractmethod
    async def get_by_id(self, user_id: UUID) -> User | None:
        """
        Получить пользователя по ID.

        Args:
            user_id: Уникальный идентификатор пользователя

        Returns:
            Объект User или None, если пользователь не найден
        """
        pass

    @abstractmethod
    async def get_by_email(self, email: str) -> User | None:
        """
        Получить пользователя по email.

        Args:
            email: Email адрес

        Returns:
            Объект User или None, если пользователь не найден
        """
        pass

    @abstractmethod
    async def create(
        self,
        first_name: str,
        last_name: str,
        patronymic: str,
        email: str,
        password_hash: str,
        role_id: UUID,
    ) -> User:
        """
        Создать нового пользователя.

        Args:
            first_name: Имя
            last_name: Фамилия
            patronymic: Отчество
            email: Email адрес
            password_hash: Хеш пароля
            role_id: ID роли

        Returns:
            Созданный объект User
        """
        pass

    @abstractmethod
    async def save(self, user: User) -> User:
        """
        Сохранить изменения пользователя.

        Args:
            user: Объект User с обновлёнными данными

        Returns:
            Сохранённый объект User
        """
        pass

    @abstractmethod
    async def delete(self, user: User) -> None:
        """
        Удалить пользователя из базы данных.

        Аргументы:
            user: Объект User для удаления
        """
        pass

    @abstractmethod
    async def get_all(self, skip: int, limit: int) -> Sequence[User]:
        """
        Получить всех пользователей с пагинацией.

        Args:
            skip: Количество пропускаемых записей
            limit: Максимальное количество записей

        Returns:
            Последовательность объектов User
        """
        pass

    @abstractmethod
    async def is_email_unique(self, email: str, exclude_id: UUID | None = None) -> bool:
        """
        Проверить уникальность email.

        Args:
            email: Email для проверки
            exclude_id: ID пользователя для исключения из проверки
                        (используется при обновлении email)

        Returns:
            True, если email уникален, иначе False
        """
        pass
