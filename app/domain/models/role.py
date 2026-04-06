import uuid
from typing import TYPE_CHECKING

from sqlalchemy import String, types
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.models.base_model import Base


if TYPE_CHECKING:
    from app.domain.models.permission import RolePermission
    from app.domain.models.user import User


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[uuid.UUID] = mapped_column(
        types.UUID, primary_key=True, default=uuid.uuid4
    )
    role_name: Mapped[str] = mapped_column(String(48), nullable=False, unique=True)
    # Relationship
    users: Mapped[list["User"]] = relationship("User", back_populates="role")
    permissions: Mapped[list["RolePermission"]] = relationship(
        "RolePermission", back_populates="role"
    )
