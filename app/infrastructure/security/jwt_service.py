import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import jwt

from app.infrastructure.settings.config import settings


@dataclass(frozen=True)
class TokenPayload:
    """Полезная нагрузка JWT токена."""

    sub: str
    id: str
    email: str
    jti: str
    exp: datetime | None = None


def _create_token(
    payload: TokenPayload, expires_delta: timedelta
) -> tuple[str, datetime]:
    """Создаёт JWT токен с указанным сроком действия."""
    now = datetime.now(UTC)
    expire = now + expires_delta
    claims = {
        "sub": payload.sub,
        "id": payload.id,
        "email": payload.email,
        "jti": payload.jti,
        "iat": now,
        "exp": expire,
    }

    return str(
        jwt.encode(
            claims, settings.SECRET_KEY.get_secret_value(), algorithm=settings.ALGORITHM
        )
    ), expire


def create_access_token(user_id: str, email: str) -> tuple[str, str, datetime]:
    """Создаёт access токен для аутентификации."""
    jti = str(uuid.uuid4())
    payload = TokenPayload(sub=email, id=user_id, email=email, jti=jti)
    token, exp = _create_token(
        payload, timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return token, jti, exp


def create_refresh_token(user_id: str, email: str) -> tuple[str, str, datetime]:
    """Создаёт refresh токен для обновления access токена."""
    jti = str(uuid.uuid4())
    payload = TokenPayload(sub=email, id=user_id, email=email, jti=jti)
    token, exp = _create_token(
        payload, timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )
    return token, jti, exp


def decode_token(token: str) -> TokenPayload:
    """Декодирует и валидирует JWT токен."""
    claims = jwt.decode(
        token, settings.SECRET_KEY.get_secret_value(), algorithms=[settings.ALGORITHM]
    )
    exp = datetime.fromtimestamp(claims["exp"], tz=UTC)
    return TokenPayload(
        sub=claims["sub"],
        id=claims["id"],
        email=claims["email"],
        jti=claims["jti"],
        exp=exp,
    )
