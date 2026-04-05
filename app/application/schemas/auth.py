from pydantic import BaseModel, Field


class TokenResponse(BaseModel):
    """Ответ с токеном после успешной аутентификации."""

    access_token: str = Field(..., description="JWT access токен для API запросов")
    token_type: str = Field(default="bearer", description="Тип токена (всегда bearer)")
    expires_in: int = Field(..., description="Время жизни access токена в секундах")
