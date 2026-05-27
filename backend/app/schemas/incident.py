"""Incident Management schemas — incidents, events, panic button."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class IncidentCreate(BaseModel):
    type: str  # breakdown, accident, complaint, panic
    severity: str  # P1, P2, P3
    vehicle_id: Optional[int] = None
    depot_id: int
    description: str


class PanicRequest(BaseModel):
    """Auto-generated P1 incident from driver panic button."""
    lat: float
    lng: float
    vehicle_id: Optional[int] = None
    description: str = "PANIC BUTTON PRESSED — Driver emergency"


class IncidentStatusUpdate(BaseModel):
    """Transition an incident to a new status with an audit note."""
    to_status: str
    note: str
    assigned_to: Optional[int] = None


class IncidentEventOut(BaseModel):
    id: int
    ts: datetime
    actor_id: int
    actor_name: Optional[str] = None
    from_status: Optional[str] = None
    to_status: str
    note: str
    model_config = {"from_attributes": True}


class IncidentOut(BaseModel):
    id: int
    type: str
    severity: str
    status: str
    raised_by: int
    assigned_to: Optional[int] = None
    vehicle_id: Optional[int] = None
    depot_id: int
    description: str
    created_at: datetime
    resolved_at: Optional[datetime] = None
    raised_by_name: Optional[str] = None
    assigned_to_name: Optional[str] = None
    events: List[IncidentEventOut] = []
    model_config = {"from_attributes": True}
