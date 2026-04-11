from uuid import UUID

import jwt
from loguru import logger

from app.application.exceptions.auth import (
    InvalidCredentialsException,
    InvalidTokenException,
    TokenExpiredException,
    WrongTokenTypeException,
)
from app.application.exceptions.role import RoleNotFoundException
from app.application.exceptions.user import EmailAlreadyExistsException
from app.application.schemas.auth import TokenResponse
from app.application.schemas.user import UserResponseBase
from app.domain.repositories.roles import IRoleRepository
from app.domain.repositories.users import IUserRepository
from app.domain.service.tokens import ITokenStoreService
from app.infrastructure.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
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
        token_service: ITokenStoreService,
    ):
        self.user_repo = user_repo
        self.role_repo = role_repo
        self.token_service = token_service

    async def authenticate(
        self, email: str, password: str
    ) -> tuple[UUID, TokenResponse]:
        """Аутентифицирует пользователя и возвращает токен."""
        user = await self.user_repo.get_by_email(email.lower())

        if not user:
            logger.warning("Попытка входа с несуществующим email: {}", email)
            raise InvalidCredentialsException("Incorrect email or password")

        if not verify_password(password, user.password_hash):
            logger.warning("Неверный пароль для email: {}", email)
            raise InvalidCredentialsException("Incorrect email or password")

        await self.token_service.clear_compromise(str(user.id))

        access_token, _, _ = create_access_token(
            user_id=str(user.id),
            email=user.email,
        )

        refresh_token, jti_refresh, exp_refresh = create_refresh_token(
            user_id=str(user.id),
            email=user.email,
        )

        await self.token_service.rotate_whitelist(
            user_id=str(user.id), jti=jti_refresh, exp=exp_refresh
        )

        return user.id, TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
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

        if not await self.user_repo.is_email_unique(email.lower()):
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
            email=email.lower(),
            password_hash=hashed_password,
            role_id=role.id,
        )

        return UserResponseBase.model_validate(new_user)

    async def refresh_token(self, refresh_token: str) -> TokenResponse:
        """Обновляет access токен с помощью refresh токена (rotation)."""
        try:
            payload = decode_token(refresh_token)

        except jwt.ExpiredSignatureError:
            raise TokenExpiredException("Refresh token has expired") from None

        except jwt.PyJWTError:
            logger.warning("Невалидный JWT при обновлении токена")
            raise InvalidTokenException("Invalid refresh token") from None

        if payload.type != "refresh":
            logger.warning("Передан access токен вместо refresh | sub={}", payload.sub)
            raise WrongTokenTypeException("Expected refresh token, got access token")

        user_id = str(payload.id)

        if not await self.token_service.is_whitelisted(
            jti=payload.jti,
            user_id=str(payload.id),
        ):
            if await self.token_service.is_session_compromised(user_id):
                logger.warning(
                    "Повторная попытка использования скомпрометированного токена | user_id={}",
                    user_id,
                )
                raise InvalidTokenException("Account suspended. Please login again.")
            logger.critical(
                "ОБНАРУЖЕНА КРАЖА ТОКЕНА | user_id={} jti={}",
                user_id,
                payload.jti,
            )
            await self.token_service.revoke_session(user_id)
            raise InvalidTokenException(
                "Suspicious activity detected. Please login again."
            )

        user = await self.user_repo.get_by_email(payload.sub)
        if not user:
            logger.warning("Пользователь не найден | sub={}", payload.sub)
            raise InvalidTokenException("Invalid refresh token")

        access_token, _, _ = create_access_token(
            user_id=str(user.id),
            email=user.email,
        )

        refresh_token_new, jti_refresh, exp_refresh = create_refresh_token(
            user_id=str(user.id),
            email=user.email,
        )

        await self.token_service.rotate_whitelist(
            user_id=str(user.id), jti=jti_refresh, exp=exp_refresh
        )

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token_new,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    async def logout(self, access_token: str, refresh_token: str) -> None:
        """Выход — отзыв access токена и удаление refresh из whitelist."""
        try:
            payload = decode_token(access_token)
            if payload.exp is not None:
                await self.token_service.add_to_blacklist(
                    jti=payload.jti, exp=payload.exp
                )
        except (jwt.PyJWTError, AttributeError):
            logger.warning("Не удалось декодировать access токен при logout")
            pass

        try:
            refresh_payload = decode_token(refresh_token, verify_exp=False)
            await self.token_service.remove_from_whitelist(
                user_id=str(refresh_payload.id)
            )
        except (jwt.PyJWTError, AttributeError):
            logger.warning("Не удалось декодировать refresh токен при logout")
            pass
