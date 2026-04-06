from uuid import UUID

from loguru import logger

from app.application.exceptions.auth import InvalidCredentialsException
from app.application.exceptions.role import RoleNotFoundException
from app.application.exceptions.user import EmailAlreadyExistsException
from app.application.schemas.auth import TokenResponse
from app.application.schemas.user import UserResponseBase
from app.domain.repositories.roles import IRoleRepository
from app.domain.repositories.users import IUserRepository
from app.infrastructure.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from app.infrastructure.settings.config import settings


class AuthService:
    """Сервис для аутентификации и регистрации пользователей"""

    def __init__(
        self,
        user_repo: IUserRepository,
        role_repo: IRoleRepository,
    ):
        self.user_repo = user_repo
        self.role_repo = role_repo

    async def authenticate(
        self, email: str, password: str
    ) -> tuple[UUID, TokenResponse]:
        """Аутентифицирует пользователя и возвращает токен."""
        user = await self.user_repo.get_by_email(email)

        if not user:
            logger.warning("Попытка входа с несуществующим email: {}", email)
            raise InvalidCredentialsException("Incorrect email or password")

        if not verify_password(password, user.password_hash):
            logger.warning("Неверный пароль для email: {}", email)
            raise InvalidCredentialsException("Incorrect email or password")

        access_token = create_access_token(
            user_id=str(user.id),
            email=user.email,
        )

        return user.id, TokenResponse(
            access_token=access_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    async def register(
        self,
        email: str,
        first_name: str,
        last_name: str,
        patronymic: str,
        password: str,
    ) -> UserResponseBase:
        """Регистрирует нового пользователя с хэшированием пароля."""

        if not await self.user_repo.is_email_unique(email):
            logger.warning("Попытка регистрации с занятым email: {}", email)
            raise EmailAlreadyExistsException("Email already exists")

        hashed_password = hash_password(password)

        role = await self.role_repo.get_by_name(settings.BASE_USER_ROLE)

        if not role:
            logger.critical(
                "Роль по умолчанию '{}' не найдена!", settings.BASE_USER_ROLE
            )
            raise RoleNotFoundException(f"Role '{settings.BASE_USER_ROLE}' not found")

        new_user = await self.user_repo.create(
            first_name=first_name,
            last_name=last_name,
            patronymic=patronymic,
            email=email,
            password_hash=hashed_password,
            role_id=role.id,
        )

        return UserResponseBase.model_validate(new_user)
