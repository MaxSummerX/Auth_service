from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class RoleCreate(BaseModel):
    """Схема для создания роли."""

    role_name: str = Field(
        ..., min_length=2, max_length=50, description="Название роли"
    )


class RoleResponse(BaseModel):
    """Схема ответа с данными роли."""

    id: UUID = Field(description="UUID роли")
    role_name: str = Field(description="Название роли")

    model_config = ConfigDict(from_attributes=True)
