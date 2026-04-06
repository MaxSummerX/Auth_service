from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ResourceCreate(BaseModel):
    """Схема для создания ресурса."""

    resource_name: str = Field(
        ..., min_length=2, max_length=100, description="Название ресурса"
    )


class ResourceResponse(BaseModel):
    """Схема ответа с данными ресурса."""

    id: UUID = Field(description="UUID ресурса")
    resource_name: str = Field(description="Название ресурса")

    model_config = ConfigDict(from_attributes=True)
