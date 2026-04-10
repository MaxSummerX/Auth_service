from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.domain.models.user import User
from app.domain.repositories.users import IUserRepository


class UserSQLAlchemyRepository(IUserRepository):
    """SQLAlchemy реализация репозитория пользователей."""

    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_by_id(self, user_id: UUID) -> User | None:
        """Получить пользователя по ID."""
        user: User | None = await self._db.scalar(
            select(User)
            .options(selectinload(User.role))
            .where(User.id == user_id, User.is_active.is_(True))
        )
        return user

    async def get_by_email(self, email: str) -> User | None:
        """Получить пользователя по email."""
        user: User | None = await self._db.scalar(
            select(User)
            .options(selectinload(User.role))
            .where(User.email == email, User.is_active.is_(True))
        )
        return user

    async def create(
        self,
        first_name: str,
        last_name: str,
        patronymic: str,
        email: str,
        password_hash: str,
        role_id: UUID,
    ) -> User:
        """Создать нового пользователя."""
        new_user = User(
            first_name=first_name,
            last_name=last_name,
            patronymic=patronymic,
            email=email,
            password_hash=password_hash,
            role_id=role_id,
        )
        self._db.add(new_user)
        await self._db.commit()
        await self._db.refresh(new_user)
        return new_user

    async def save(self, user: User) -> User:
        """Сохранить изменения пользователя."""
        await self._db.commit()
        await self._db.refresh(user)
        return user

    async def delete(self, user: User) -> None:
        """Удалить пользователя из базы данных."""
        await self._db.delete(user)
        await self._db.commit()

    async def get_all(self, skip: int, limit: int) -> Sequence[User]:
        """Получить всех пользователей с пагинацией."""
        users = await self._db.scalars(select(User).offset(skip).limit(limit))
        return users.all()

    async def is_email_unique(self, email: str, exclude_id: UUID | None = None) -> bool:
        """Проверить уникальность email."""
        query = select(User).where(User.email == email)
        if exclude_id:
            query = query.where(User.id != exclude_id)
        result = await self._db.scalar(query)
        return result is None
