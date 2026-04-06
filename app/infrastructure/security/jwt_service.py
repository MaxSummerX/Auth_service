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


def _create_token(payload: TokenPayload, expires_delta: timedelta) -> str:
    """Создаёт JWT токен с указанным сроком действия."""
    expire = datetime.now(UTC) + expires_delta
    claims = {
        "sub": payload.sub,
        "id": payload.id,
        "email": payload.email,
        "iat": datetime.now(UTC),
        "exp": expire,
    }
    return str(
        jwt.encode(
            claims, settings.SECRET_KEY.get_secret_value(), algorithm=settings.ALGORITHM
        )
    )


def create_access_token(user_id: str, email: str) -> str:
    """Создаёт access токен для аутентификации."""
    payload = TokenPayload(sub=email, id=user_id, email=email)
    return _create_token(
        payload, timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )


def decode_token(token: str) -> TokenPayload:
    """Декодирует и валидирует JWT токен."""
    claims = jwt.decode(
        token, settings.SECRET_KEY.get_secret_value(), algorithms=[settings.ALGORITHM]
    )
    return TokenPayload(sub=claims["sub"], id=claims["id"], email=claims["email"])
