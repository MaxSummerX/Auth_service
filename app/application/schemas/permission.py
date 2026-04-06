from __future__ import annotations

from typing import TYPE_CHECKING, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


if TYPE_CHECKING:
    from app.application.schemas.resource import ResourceResponse
    from app.application.schemas.role import RoleResponse


ActionType = Literal["read", "write", "delete"]


class PermissionCreate(BaseModel):
    """Схема для создания права доступа."""

    role_id: UUID = Field(description="UUID роли")
    resource_id: UUID = Field(description="UUID ресурса")
    action: ActionType = Field(description="Действие")


class PermissionResponse(BaseModel):
    """Схема ответа с данными права доступа."""

    id: UUID = Field(description="UUID права")
    role_id: UUID = Field(description="UUID роли")
    resource_id: UUID = Field(description="UUID ресурса")
    action: ActionType = Field(description="Действие")

    model_config = ConfigDict(from_attributes=True)


class PermissionDetailResponse(BaseModel):
    """Схема ответа с детальными данными права доступа."""

    id: UUID = Field(description="UUID права")
    role_id: UUID = Field(description="UUID роли")
    role: RoleResponse = Field(description="Роль")
    resource_id: UUID = Field(description="UUID ресурса")
    resource: ResourceResponse = Field(description="Ресурс")
    action: ActionType = Field(description="Действие")

    model_config = ConfigDict(from_attributes=True)
