from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database.connection import async_session_maker


async def get_async_db() -> AsyncGenerator[AsyncSession]:
    """Dependency-функция для получения асинхронной сессии SQLAlchemy."""
    async with async_session_maker() as session:
        yield session
