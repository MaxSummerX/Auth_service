from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.infrastructure.settings.config import settings


DATABASE_URL = settings.DATABASE_URL
DEBUG = settings.DEBUG

async_engine = create_async_engine(DATABASE_URL, echo=DEBUG)

async_session_maker = async_sessionmaker(
    async_engine, expire_on_commit=False, class_=AsyncSession
)
