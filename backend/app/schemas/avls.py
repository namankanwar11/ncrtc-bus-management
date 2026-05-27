"""AVLS schemas — GPS pings and vehicle tracking."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class GpsPingOut(BaseModel):
    id: int
    vehicle_id: int
    ts: datetime
    lat: float
    lng: float
    speed_kmh: float
    ignition_on: bool
    model_config = {"from_attributes": True}


class VehicleLive(BaseModel):
    """A single vehicle's latest position for the live map."""
    vehicle_id: int
    reg_no: str
    lat: float
    lng: float
    speed_kmh: float
    ignition_on: bool
    ts: datetime
    driver_name: Optional[str] = None
    route_code: Optional[str] = None
    route_name: Optional[str] = None


class VehicleDetail(BaseModel):
    """Side-panel info when clicking a marker."""
    vehicle_id: int
    reg_no: str
    depot_name: str
    driver_name: Optional[str] = None
    route_code: Optional[str] = None
    route_name: Optional[str] = None
    recent_pings: List[GpsPingOut] = []
