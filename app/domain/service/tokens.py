from abc import ABC, abstractmethod
from datetime import datetime


class ITokenStoreService(ABC):
    """Интерфейс сервиса для управления whitelist и blacklist JWT токенов."""

    @abstractmethod
    async def is_whitelisted(self, jti: str, user_id: str) -> bool:
        """Проверяет, находится ли токен в whitelist."""

    @abstractmethod
    async def remove_from_whitelist(self, user_id: str) -> None:
        """Удаляет токен пользователя из whitelist."""

    @abstractmethod
    async def rotate_whitelist(self, user_id: str, jti: str, exp: datetime) -> None:
        """Создаёт или замещает refresh токен пользователя (атомарно)."""

    @abstractmethod
    async def add_to_blacklist(self, jti: str, exp: datetime) -> None:
        """Добавляет токен в blacklist."""

    @abstractmethod
    async def is_blacklisted(self, jti: str) -> bool:
        """Проверяет, находится ли токен в blacklist."""

    @abstractmethod
    async def revoke_session(self, user_id: str) -> None:
        """Отзывает сессию пользователя при обнаружении компрометации."""

    @abstractmethod
    async def is_session_compromised(self, user_id: str) -> bool:
        """Проверяет, была ли скомпрометирована сессия пользователя."""

    @abstractmethod
    async def clear_compromise(self, user_id: str) -> None:
        """Снимает флаг компрометации при успешном повторном логине."""
