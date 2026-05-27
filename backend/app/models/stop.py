"""
Stop model — a named bus stop with coordinates.
"""

from typing import TYPE_CHECKING, List

from sqlalchemy import Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.route import RouteStop


class Stop(Base):
    __tablename__ = "stop"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    lat: Mapped[float] = mapped_column(Float, nullable=False)
    lng: Mapped[float] = mapped_column(Float, nullable=False)

    # ── Relationships ──────────────────────────────────────────
    route_stops: Mapped[List["RouteStop"]] = relationship(back_populates="stop")

    def __repr__(self) -> str:
        return f"<Stop {self.name}>"
