import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, UniqueConstraint, types
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.models.base_model import Base
from app.domain.models.role import Role


if TYPE_CHECKING:
    from app.domain.models.resource import Resource
    from app.domain.models.role import Role


class RolePermission(Base):
    __tablename__ = "role_permissions"

    id: Mapped[uuid.UUID] = mapped_column(
        types.UUID, primary_key=True, default=uuid.uuid4
    )
    role_id: Mapped[uuid.UUID] = mapped_column(
        types.UUID, ForeignKey("roles.id"), nullable=False
    )
    resource_id: Mapped[uuid.UUID] = mapped_column(
        types.UUID, ForeignKey("resources.id"), nullable=False
    )
    action: Mapped[str] = mapped_column(String(48), nullable=False)

    role: Mapped["Role"] = relationship("Role", back_populates="permissions")
    resource: Mapped["Resource"] = relationship(
        "Resource", back_populates="permissions"
    )

    __table_args__ = (
        UniqueConstraint(
            "role_id", "resource_id", "action", name="unique_role_resource_action"
        ),
    )
