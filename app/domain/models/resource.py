import uuid
from typing import TYPE_CHECKING

from sqlalchemy import String, types
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.models.base_model import Base


if TYPE_CHECKING:
    from app.domain.models.role import RolePermission


class Resource(Base):
    __tablename__ = "resources"

    id: Mapped[uuid.UUID] = mapped_column(
        types.UUID, primary_key=True, default=uuid.uuid4
    )
    resource_name: Mapped[str] = mapped_column(String(96), nullable=False, unique=True)
    # Relationship
    permissions: Mapped[list["RolePermission"]] = relationship(
        "RolePermission", back_populates="resource"
    )
