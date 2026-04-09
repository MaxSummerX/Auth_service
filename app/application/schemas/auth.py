from pydantic import BaseModel, ConfigDict, Field


class TokenResponse(BaseModel):
    """Ответ с токеном после успешной аутентификации или обновления."""

    access_token: str = Field(..., description="JWT access токен для API запросов")
    refresh_token: str = Field(
        ..., description="JWT refresh токен для обновления access токена"
    )
    token_type: str = Field(default="bearer", description="Тип токена (всегда bearer)")
    expires_in: int = Field(..., description="Время жизни access токена в секундах")

    model_config = ConfigDict(from_attributes=True)


class RefreshRequest(BaseModel):
    """Запрос на обновление access токена."""

    refresh_token: str = Field(..., min_length=1, description="Refresh JWT токен")


class LogoutRequest(BaseModel):
    """Запрос на выход из системы."""

    access_token: str = Field(..., min_length=1, description="JWT access токен")
    refresh_token: str = Field(..., min_length=1, description="Refresh JWT токен")
