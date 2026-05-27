"""
Vehicle model — a bus registered to a depot.
"""

import enum
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.depot import Depot
    from app.models.duty import Duty
    from app.models.gps_ping import GpsPing
    from app.models.incident import Incident


class VehicleStatus(str, enum.Enum):
    """Operational status of a bus."""
    ACTIVE = "active"
    MAINTENANCE = "maintenance"
    RETIRED = "retired"


class Vehicle(Base):
    __tablename__ = "vehicle"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    reg_no: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    depot_id: Mapped[int] = mapped_column(ForeignKey("depot.id"), nullable=False)
    status: Mapped[VehicleStatus] = mapped_column(
        Enum(VehicleStatus, name="vehicle_status", native_enum=False),
        default=VehicleStatus.ACTIVE,
        nullable=False,
    )

    # ── Relationships ──────────────────────────────────────────
    depot: Mapped["Depot"] = relationship(back_populates="vehicles")
    duties: Mapped[List["Duty"]] = relationship(back_populates="vehicle")
    gps_pings: Mapped[List["GpsPing"]] = relationship(back_populates="vehicle")
    incidents: Mapped[List["Incident"]] = relationship(back_populates="vehicle")

    def __repr__(self) -> str:
        return f"<Vehicle {self.reg_no}>"
