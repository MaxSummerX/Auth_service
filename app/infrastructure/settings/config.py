from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


_PROJECT_ROOT = Path(__file__).parent.parent.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=_PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    DATABASE_URL: str = Field(..., description="Строка подключения к БД")

    SECRET_KEY: SecretStr = Field(..., description="Секретный ключ для JWT токенов")
    ALGORITHM: str = Field(default="HS256", description="Алгоритм шифрования JWT")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30, description="Время жизни access токена в минутах"
    )
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(
        default=7, description="Время жизни refresh токена в днях"
    )

    API_PREFIX: str = Field(default="/api/v1", description="Префикс API")
    DEBUG: bool = Field(default=False, description="Режим отладки")

    CORS_PRODUCTION: str = Field(
        default="https://mydomain.com",
        description="CORS origins для production",
    )
    CORS_DEVELOPMENT: str = Field(
        default="http://localhost:8000,http://127.0.0.1:8000",
        description="CORS origins для development",
    )

    BASE_USER_ROLE: str = Field(
        default="user", description="Базовая роль для новых пользователей"
    )

    @property
    def is_development(self) -> bool:
        """Проверка режима разработки."""
        return self.DEBUG

    @property
    def cors_origins_list(self) -> list[str]:
        """Текущие CORS origins в зависимости от режима."""
        raw_urls = self.CORS_DEVELOPMENT if self.DEBUG else self.CORS_PRODUCTION
        return [url.strip() for url in raw_urls.split(",")]


settings = Settings()
