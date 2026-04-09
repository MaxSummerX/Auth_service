from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from loguru import logger
from redis.asyncio import ConnectionPool
from redis.asyncio import Redis as AsyncRedis

from app.infrastructure.settings.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Управляет жизненным циклом приложения"""
    logger.info("Подключение к Redis")

    pool_kwargs = {
        "max_connections": settings.REDIS_MAX_CONNECTIONS,
        "retry_on_timeout": True,
        "socket_timeout": settings.REDIS_SOCKET_TIMEOUT,
        "health_check_interval": settings.REDIS_HEALTH_CHECK_INTERVAL,
        "decode_responses": True,
    }

    whitelist_pool = ConnectionPool.from_url(settings.redis_whitelist, **pool_kwargs)
    blacklist_pool = ConnectionPool.from_url(settings.redis_blacklist, **pool_kwargs)

    app.state.redis_whitelist = AsyncRedis(connection_pool=whitelist_pool)
    app.state.redis_blacklist = AsyncRedis(connection_pool=blacklist_pool)

    await app.state.redis_whitelist.ping()
    await app.state.redis_blacklist.ping()
    logger.info("Redis подключён (whitelist, blacklist)")

    try:
        yield
    finally:
        logger.info("Закрытие Redis-подключений")
        await app.state.redis_whitelist.aclose()
        await app.state.redis_blacklist.aclose()
