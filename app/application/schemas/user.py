import re
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    ValidationInfo,
    field_validator,
)


class BaseUser(BaseModel):
    """
    Базовая схема пользователя для работы паролями
    """

    password: str = Field(
        ..., min_length=8, max_length=255, description="Пароль (минимум 8 символов)"
    )

    @field_validator("password")
    @classmethod
    def password_complexity(cls, value: str) -> str:
        """
        Валидация сложности пароля.

        Требования:
        - Минимум 1 заглавная буква
        - Минимум 1 строчная буква
        - Минимум 1 цифра
        - Минимум 1 спецсимвол
        """
        requirements = []

        if not re.search(r"[A-Z]", value):
            requirements.append("one uppercase letter")

        if not re.search(r"[a-z]", value):
            requirements.append("one lowercase letter")

        if not re.search(r"\d", value):
            requirements.append("one digit")

        if not re.search(r"[!@#$%^&*()_{}:.<>?]", value):
            requirements.append("one special character (!@#$%^&*()_{}:.<>?)")

        if requirements:
            missing = ", ".join(requirements)
            raise ValueError(f"Password must contain at least: {missing}")

        return value


class UserRegister(BaseUser):
    """Схема для регистрации пользователя."""

    first_name: str = Field(
        ..., min_length=3, max_length=50, description="Имя пользователя"
    )
    last_name: str = Field(
        ..., min_length=3, max_length=50, description="Фамилия пользователя"
    )
    patronymic: str = Field(
        ..., min_length=3, max_length=50, description="Отчество пользователя"
    )
    email: EmailStr = Field(..., max_length=255, description="Email пользователя")
    password_confirm: str = Field(..., description="Подтверждение пароля")

    @field_validator("password_confirm")
    @classmethod
    def password_match(cls, value: str, info: ValidationInfo) -> str:
        if "password" in info.data and value != info.data["password"]:
            raise ValueError("Passwords do not match")
        return value


class UserUpdateProfile(BaseModel):
    """Схема для обновления дополнительных данных пользователя."""

    first_name: str | None = Field(None, max_length=50, description="Имя пользователя")
    last_name: str | None = Field(
        None, max_length=50, description="Фамилия пользователя"
    )
    patronymic: str | None = Field(
        None, max_length=50, description="Отчество пользователя"
    )


class UserResponseBase(BaseModel):
    """Схема для ответа с основными данными пользователя."""

    id: UUID = Field(description="UUID пользователя")
    first_name: str = Field(description="Имя пользователя")
    last_name: str = Field(description="Фамилия пользователя")
    patronymic: str = Field(description="Отчество пользователя")
    email: EmailStr = Field(description="Email пользователя")

    model_config = ConfigDict(from_attributes=True)
