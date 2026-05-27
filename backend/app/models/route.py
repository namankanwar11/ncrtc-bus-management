"""
Route & RouteStop models — bus routes with ordered stops.
"""

from typing import TYPE_CHECKING, List

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.depot import Depot
    from app.models.duty import Duty
    from app.models.stop import Stop


class Route(Base):
    __tablename__ = "route"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    depot_id: Mapped[int] = mapped_column(ForeignKey("depot.id"), nullable=False)

    # ── Relationships ──────────────────────────────────────────
    depot: Mapped["Depot"] = relationship(back_populates="routes")
    route_stops: Mapped[List["RouteStop"]] = relationship(
        back_populates="route", order_by="RouteStop.sequence"
    )
    duties: Mapped[List["Duty"]] = relationship(back_populates="route")

    def __repr__(self) -> str:
        return f"<Route {self.code} — {self.name}>"


class RouteStop(Base):
    """Association table linking a route to its ordered stops."""

    __tablename__ = "route_stop"

    route_id: Mapped[int] = mapped_column(
        ForeignKey("route.id"), primary_key=True
    )
    stop_id: Mapped[int] = mapped_column(
        ForeignKey("stop.id"), primary_key=True
    )
    sequence: Mapped[int] = mapped_column(Integer, nullable=False)
    planned_offset_min: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0,
        doc="Minutes from the start of the trip this stop should be reached."
    )

    # ── Relationships ──────────────────────────────────────────
    route: Mapped["Route"] = relationship(back_populates="route_stops")
    stop: Mapped["Stop"] = relationship(back_populates="route_stops")
