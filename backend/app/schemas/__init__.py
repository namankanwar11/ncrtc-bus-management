"""Schemas package — Pydantic request/response models."""

from app.schemas.auth import TokenResponse, UserOut  # noqa: F401
from app.schemas.admin import (  # noqa: F401
    DepotCreate, DepotOut,
    VehicleCreate, VehicleOut,
    UserCreate, UserUpdate,
    StopCreate, StopOut,
    RouteCreate, RouteOut, RouteStopIn, RouteStopOut,
)
from app.schemas.avls import GpsPingOut, VehicleLive, VehicleDetail  # noqa: F401
from app.schemas.scheduling import DutyCreate, DutyOut, DutyAck  # noqa: F401
from app.schemas.incident import (  # noqa: F401
    IncidentCreate, IncidentOut, IncidentStatusUpdate,
    IncidentEventOut, PanicRequest,
)
from app.schemas.notice import (  # noqa: F401
    NoticeCreate, NoticeOut, NoticeDetail, NoticeReadOut,
)
