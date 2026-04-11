from collections.abc import Awaitable, Callable
from typing import cast

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from loguru import logger
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.services.admin_service import AdminService
from app.application.services.auth_service import AuthService
from app.application.services.user_service import UserService
from app.domain.models.user import User
from app.domain.repositories.permissions import IPermissionRepository
from app.domain.repositories.roles import IRoleRepository
from app.domain.repositories.users import IUserRepository
from app.domain.service.tokens import ITokenStoreService
from app.infrastructure.database.dependencies import get_async_db
from app.infrastructure.persistence.sqlalchemy.permission_repository import (
    PermissionSQLAlchemyRepository,
)
from app.infrastructure.persistence.sqlalchemy.role_repository import (
    RoleSQLAlchemyRepository,
)
from app.infrastructure.persistence.sqlalchemy.user_repository import (
    UserSQLAlchemyRepository,
)
from app.infrastructure.redis.token_store import TokenStoreService
from app.infrastructure.security.jwt_service import TokenPayload, decode_token
from app.infrastructure.settings.config import settings


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login")


async def get_user_repository(
    db: AsyncSession = Depends(get_async_db),
) -> IUserRepository:
    """Создаёт и возвращает репозиторий пользователей с SQLAlchemy."""
    return UserSQLAlchemyRepository(db)


async def get_user_service(
    user_repo: IUserRepository = Depends(get_user_repository),
) -> UserService:
    """Создаёт и возвращает сервис для управления пользователями."""
    return UserService(user_repo)


async def get_role_repository(
    db: AsyncSession = Depends(get_async_db),
) -> IRoleRepository:
    """Создаёт и возвращает репозиторий ролей."""
    return RoleSQLAlchemyRepository(db)


async def get_redis_whitelist(request: Request) -> Redis:
    """Возвращает Redis клиент для whitelist из состояния приложения."""
    return cast(Redis, request.app.state.redis_whitelist)


async def get_redis_blacklist(request: Request) -> Redis:
    """Возвращает Redis клиент для blacklist из состояния приложения."""
    return cast(Redis, request.app.state.redis_blacklist)


async def get_token_store_service(
    redis_whitelist: Redis = Depends(get_redis_whitelist),
    redis_blacklist: Redis = Depends(get_redis_blacklist),
) -> ITokenStoreService:
    """Создаёт и возвращает сервис для управления токенами."""
    return TokenStoreService(
        redis_whitelist=redis_whitelist,
        redis_blacklist=redis_blacklist,
    )


async def get_auth_service(
    user_repo: IUserRepository = Depends(get_user_repository),
    role_repo: IRoleRepository = Depends(get_role_repository),
    token_service: ITokenStoreService = Depends(get_token_store_service),
) -> AuthService:
    """Создаёт и возвращает сервис для аутентификации и регистрации."""
    return AuthService(user_repo, role_repo, token_service)


async def get_permission_repository(
    db: AsyncSession = Depends(get_async_db),
) -> IPermissionRepository:
    """Создаёт и возвращает репозиторий прав доступа."""
    return PermissionSQLAlchemyRepository(db)


async def get_admin_service(
    user_repo: IUserRepository = Depends(get_user_repository),
    role_repo: IRoleRepository = Depends(get_role_repository),
    permission_repo: IPermissionRepository = Depends(get_permission_repository),
) -> AdminService:
    """Создаёт и возвращает сервис для управления ролями и правами."""
    return AdminService(user_repo, role_repo, permission_repo)


async def get_current_user(
    request: Request,
    token: str = Depends(oauth2_scheme),
    user_repo: IUserRepository = Depends(get_user_repository),
    token_service: ITokenStoreService = Depends(get_token_store_service),
) -> User:
    """Декодирует JWT токен и возвращает текущего авторизованного пользователя."""
    client_ip = request.client.host if request.client else "unknown"
    endpoint = request.url.path
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload: TokenPayload = decode_token(token)
        email = payload.sub
        if email is None:
            logger.warning("JWT без sub | ip={} endpoint={}", client_ip, endpoint)
            raise credentials_exception from None

        if await token_service.is_blacklisted(payload.jti):
            logger.warning(
                "Отозванный токен | ip={} endpoint={} jti={}",
                client_ip,
                endpoint,
                payload.jti,
            )
            raise credentials_exception from None

        if await token_service.is_session_compromised(str(payload.id)):
            logger.warning(
                "Скомпрометированная сессия | ip={} user_id={}",
                client_ip,
                payload.id,
            )
            raise credentials_exception from None

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None

    except jwt.PyJWTError:
        logger.warning("Невалидный JWT | ip={} endpoint={}", client_ip, endpoint)
        raise credentials_exception from None

    user = await user_repo.get_by_email(email)
    if user is None:
        logger.warning(
            "Пользователь не найден | ip={} endpoint={}", client_ip, endpoint
        )
        raise credentials_exception from None
    return user


async def require_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """Проверяет что текущий пользователь является администратором."""
    if not current_user.role or current_user.role.role_name != settings.ADMIN_ROLE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: admins only",
        )
    return current_user


def require_permission(
    resource_name: str, action: str
) -> Callable[[], Awaitable[User]]:
    """Фабрика зависимостей для проверки прав доступа."""

    async def _check(
        current_user: User = Depends(get_current_user),
        permission_repo: IPermissionRepository = Depends(get_permission_repository),
    ) -> User:
        if not current_user.role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access forbidden: no role assigned",
            )
        has_access = await permission_repo.has_permission(
            role_id=current_user.role_id,
            resource_name=resource_name,
            action=action,
        )
        if not has_access:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access forbidden: no '{action}' on '{resource_name}'",
            )
        return current_user

    return _check
