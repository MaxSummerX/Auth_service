from datetime import UTC, datetime

from loguru import logger
from redis.asyncio import Redis

from app.domain.service.tokens import ITokenStoreService
from app.infrastructure.settings.config import settings


class TokenStoreService(ITokenStoreService):
    """Redis-реализация хранилища токенов.

    Whitelist: один refresh-токен на пользователя (ключ по user_id).
    Blacklist: отозванные access-токены (ключ по jti) с автоудалением по TTL.
    """

    _WHITELIST_PREFIX = "auth:whitelist:"
    _BLACKLIST_PREFIX = "auth:blacklist:"
    _COMPROMISED_PREFIX = "auth:compromised:"

    def __init__(
        self,
        redis_whitelist: Redis,
        redis_blacklist: Redis,
    ):
        self.redis_whitelist = redis_whitelist
        self.redis_blacklist = redis_blacklist

    async def is_whitelisted(self, jti: str, user_id: str) -> bool:
        """Проверяет, находится ли токен в whitelist."""
        stored_jti = await self.redis_whitelist.get(
            f"{self._WHITELIST_PREFIX}{user_id}"
        )
        return stored_jti is not None and stored_jti == jti

    async def remove_from_whitelist(self, user_id: str) -> None:
        """Удаляет токен пользователя из whitelist."""
        await self.redis_whitelist.delete(f"{self._WHITELIST_PREFIX}{user_id}")

    async def rotate_whitelist(self, user_id: str, jti: str, exp: datetime) -> None:
        """Атомарная замена refresh токена (rotation)."""
        ttl = int((exp - datetime.now(UTC)).total_seconds())
        if ttl <= 0:
            logger.warning("Истёкший токен при rotation | user_id={}", user_id)
            return
        async with self.redis_whitelist.pipeline() as pipe:
            pipe.delete(f"{self._WHITELIST_PREFIX}{user_id}")
            pipe.setex(f"{self._WHITELIST_PREFIX}{user_id}", ttl, jti)
            await pipe.execute()

    async def add_to_blacklist(self, jti: str, exp: datetime) -> None:
        """Добавляет токен в blacklist до истечения его срока."""
        ttl = int((exp - datetime.now(UTC)).total_seconds())
        if ttl <= 0:
            return
        await self.redis_blacklist.setex(
            f"{self._BLACKLIST_PREFIX}{jti}", ttl, "revoked"
        )

    async def is_blacklisted(self, jti: str) -> bool:
        """Проверяет, отозван ли токен."""
        return bool(await self.redis_blacklist.exists(f"{self._BLACKLIST_PREFIX}{jti}"))

    async def revoke_session(self, user_id: str) -> None:
        """Отзывает сессию при обнаружении компрометации."""
        ttl = settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
        async with self.redis_whitelist.pipeline() as pipe:
            pipe.delete(f"{self._WHITELIST_PREFIX}{user_id}")
            pipe.setex(f"{self._COMPROMISED_PREFIX}{user_id}", ttl, "1")
            await pipe.execute()

        logger.warning("Сессия отозвана (компрометация) | user_id={}", user_id)

    async def is_session_compromised(self, user_id: str) -> bool:
        """Проверяет флаг компрометации сессии."""
        return bool(
            await self.redis_whitelist.exists(f"{self._COMPROMISED_PREFIX}{user_id}")
        )

    async def clear_compromise(self, user_id: str) -> None:
        """Снимает флаг компрометации при повторном логине."""
        await self.redis_whitelist.delete(f"{self._COMPROMISED_PREFIX}{user_id}")
