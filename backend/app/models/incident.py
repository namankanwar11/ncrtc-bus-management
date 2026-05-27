"""
Incident & IncidentEvent models — incident management with audit trail.
"""

import enum
from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.depot import Depot
    from app.models.user import User
    from app.models.vehicle import Vehicle


# ── Enums ──────────────────────────────────────────────────────

class IncidentType(str, enum.Enum):
    BREAKDOWN = "breakdown"
    ACCIDENT = "accident"
    COMPLAINT = "complaint"
    PANIC = "panic"


class IncidentSeverity(str, enum.Enum):
    P1 = "P1"  # 1-hour SLA
    P2 = "P2"  # 4-hour SLA
    P3 = "P3"  # 24-hour SLA


class IncidentStatus(str, enum.Enum):
    OPEN = "open"
    ACKNOWLEDGED = "acknowledged"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


# ── Models ─────────────────────────────────────────────────────

class Incident(Base):
    __tablename__ = "incident"
    __table_args__ = (
        Index("ix_incident_status_depot", "status", "depot_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    type: Mapped[IncidentType] = mapped_column(
        Enum(IncidentType, name="incident_type", native_enum=False), nullable=False
    )
    severity: Mapped[IncidentSeverity] = mapped_column(
        Enum(IncidentSeverity, name="incident_severity", native_enum=False),
        nullable=False,
    )
    status: Mapped[IncidentStatus] = mapped_column(
        Enum(IncidentStatus, name="incident_status", native_enum=False),
        default=IncidentStatus.OPEN,
        nullable=False,
    )
    raised_by: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)
    assigned_to: Mapped[Optional[int]] = mapped_column(
        ForeignKey("user.id"), nullable=True
    )
    vehicle_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("vehicle.id"), nullable=True
    )
    depot_id: Mapped[int] = mapped_column(ForeignKey("depot.id"), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # ── Relationships ──────────────────────────────────────────
    raised_by_user: Mapped["User"] = relationship(
        back_populates="raised_incidents", foreign_keys=[raised_by]
    )
    assigned_to_user: Mapped[Optional["User"]] = relationship(
        back_populates="assigned_incidents", foreign_keys=[assigned_to]
    )
    vehicle: Mapped[Optional["Vehicle"]] = relationship(back_populates="incidents")
    depot: Mapped["Depot"] = relationship(back_populates="incidents")
    events: Mapped[List["IncidentEvent"]] = relationship(
        back_populates="incident", order_by="IncidentEvent.ts"
    )

    def __repr__(self) -> str:
        return f"<Incident #{self.id} {self.severity.value} {self.status.value}>"


class IncidentEvent(Base):
    """Audit log entry — every state change must record who, when, and why."""

    __tablename__ = "incident_event"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    incident_id: Mapped[int] = mapped_column(
        ForeignKey("incident.id"), nullable=False
    )
    ts: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    actor_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)
    from_status: Mapped[Optional[IncidentStatus]] = mapped_column(
        Enum(IncidentStatus, name="incident_status", native_enum=False, create_constraint=False),
        nullable=True,
    )
    to_status: Mapped[IncidentStatus] = mapped_column(
        Enum(IncidentStatus, name="incident_status", native_enum=False, create_constraint=False),
        nullable=False,
    )
    note: Mapped[str] = mapped_column(Text, nullable=False)

    # ── Relationships ──────────────────────────────────────────
    incident: Mapped["Incident"] = relationship(back_populates="events")
    actor: Mapped["User"] = relationship(back_populates="incident_events")

    def __repr__(self) -> str:
        return f"<IncidentEvent {self.from_status}→{self.to_status}>"
