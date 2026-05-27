"""
Models package — imports all ORM models so Alembic and the app
can discover them from a single `from app.models import *`.
"""

from app.database import Base  # noqa: F401 — re-export Base

from app.models.depot import Depot  # noqa: F401
from app.models.vehicle import Vehicle, VehicleStatus  # noqa: F401
from app.models.user import User, UserRole  # noqa: F401
from app.models.stop import Stop  # noqa: F401
from app.models.route import Route, RouteStop  # noqa: F401
from app.models.duty import Duty, DutyStatus  # noqa: F401
from app.models.gps_ping import GpsPing  # noqa: F401
from app.models.incident import (  # noqa: F401
    Incident,
    IncidentEvent,
    IncidentSeverity,
    IncidentStatus,
    IncidentType,
)
from app.models.notice import Notice, NoticeRead  # noqa: F401

__all__ = [
    "Base",
    "Depot",
    "Vehicle", "VehicleStatus",
    "User", "UserRole",
    "Stop",
    "Route", "RouteStop",
    "Duty", "DutyStatus",
    "GpsPing",
    "Incident", "IncidentEvent", "IncidentType", "IncidentSeverity", "IncidentStatus",
    "Notice", "NoticeRead",
]
