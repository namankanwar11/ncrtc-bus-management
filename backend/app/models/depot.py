"""
Depot model — represents an NCRTC bus depot with geographic boundaries.
"""

from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.incident import Incident
    from app.models.route import Route
    from app.models.user import User
    from app.models.vehicle import Vehicle


class Depot(Base):
    """
    A physical bus depot in the NCR network.

    Columns
    -------
    polygon_geojson : GeoJSON string describing the depot's boundary.
        Used for geofence-breach detection via PostGIS functions.
    """

    __tablename__ = "depot"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    location_lat: Mapped[float] = mapped_column(Float, nullable=False)
    location_lng: Mapped[float] = mapped_column(Float, nullable=False)
    polygon_geojson: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # ── Relationships ──────────────────────────────────────────
    vehicles: Mapped[List["Vehicle"]] = relationship(back_populates="depot")
    users: Mapped[List["User"]] = relationship(back_populates="depot")
    routes: Mapped[List["Route"]] = relationship(back_populates="depot")
    incidents: Mapped[List["Incident"]] = relationship(back_populates="depot")

    def __repr__(self) -> str:
        return f"<Depot {self.code} — {self.name}>"
