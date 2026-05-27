"""
GpsPing model — telemetry rows inserted by the tick script.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Index, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.vehicle import Vehicle


class GpsPing(Base):
    """
    Each row is a single GPS reading for a vehicle.
    The tick script inserts one row per active vehicle every ~7 seconds.
    """

    __tablename__ = "gps_ping"
    __table_args__ = (
        # Mandatory composite index for fast "latest ping" and history queries
        Index("ix_gps_ping_vehicle_ts", "vehicle_id", "ts", postgresql_using="btree"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicle.id"), nullable=False)
    ts: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    lat: Mapped[float] = mapped_column(Float, nullable=False)
    lng: Mapped[float] = mapped_column(Float, nullable=False)
    speed_kmh: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    ignition_on: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # ── Relationships ──────────────────────────────────────────
    vehicle: Mapped["Vehicle"] = relationship(back_populates="gps_pings")

    def __repr__(self) -> str:
        return f"<GpsPing v={self.vehicle_id} @ {self.ts}>"
