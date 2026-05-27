"""
Duty model — daily driver/conductor assignment to a vehicle and route.
"""

import enum
from datetime import date, datetime, time
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Date, DateTime, Enum, ForeignKey, Index, Integer, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.route import Route
    from app.models.user import User
    from app.models.vehicle import Vehicle


class DutyStatus(str, enum.Enum):
    SCHEDULED = "scheduled"
    ACKNOWLEDGED = "acknowledged"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Duty(Base):
    __tablename__ = "duty"
    __table_args__ = (
        Index("ix_duty_date_depot", "date"),  # Mandatory index
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicle.id"), nullable=False)
    driver_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)
    conductor_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("user.id"), nullable=True
    )
    route_id: Mapped[int] = mapped_column(ForeignKey("route.id"), nullable=False)
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)
    status: Mapped[DutyStatus] = mapped_column(
        Enum(DutyStatus, name="duty_status", native_enum=False),
        default=DutyStatus.SCHEDULED,
        nullable=False,
    )
    ack_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # ── Relationships ──────────────────────────────────────────
    vehicle: Mapped["Vehicle"] = relationship(back_populates="duties")
    driver: Mapped["User"] = relationship(
        back_populates="driver_duties", foreign_keys=[driver_id]
    )
    conductor: Mapped[Optional["User"]] = relationship(
        back_populates="conductor_duties", foreign_keys=[conductor_id]
    )
    route: Mapped["Route"] = relationship(back_populates="duties")

    def __repr__(self) -> str:
        return f"<Duty {self.date} vehicle={self.vehicle_id} driver={self.driver_id}>"
