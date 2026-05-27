"""
User model — operators, drivers, managers, admins, executives.
"""

import enum
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.depot import Depot
    from app.models.duty import Duty
    from app.models.incident import Incident
    from app.models.incident import IncidentEvent
    from app.models.notice import NoticeRead


class UserRole(str, enum.Enum):
    """RBAC roles enforced at every API endpoint."""
    DRIVER = "driver"
    DEPOT_MANAGER = "depot_manager"
    CONTROL_ROOM = "control_room"
    ADMIN = "admin"
    EXECUTIVE = "executive"


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role", native_enum=False),
        nullable=False,
    )
    depot_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("depot.id"), nullable=True
    )
    phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    # ── Relationships ──────────────────────────────────────────
    depot: Mapped[Optional["Depot"]] = relationship(back_populates="users")
    driver_duties: Mapped[List["Duty"]] = relationship(
        back_populates="driver", foreign_keys="Duty.driver_id"
    )
    conductor_duties: Mapped[List["Duty"]] = relationship(
        back_populates="conductor", foreign_keys="Duty.conductor_id"
    )
    raised_incidents: Mapped[List["Incident"]] = relationship(
        back_populates="raised_by_user", foreign_keys="Incident.raised_by"
    )
    assigned_incidents: Mapped[List["Incident"]] = relationship(
        back_populates="assigned_to_user", foreign_keys="Incident.assigned_to"
    )
    incident_events: Mapped[List["IncidentEvent"]] = relationship(
        back_populates="actor"
    )
    notice_reads: Mapped[List["NoticeRead"]] = relationship(back_populates="user")

    def __repr__(self) -> str:
        return f"<User {self.username} ({self.role.value})>"
