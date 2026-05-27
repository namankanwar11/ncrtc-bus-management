"""
Admin / master-data schemas — Depot, Vehicle, User, Stop, Route CRUD.
"""

from typing import List, Optional
from pydantic import BaseModel


# ── Depot ──────────────────────────────────────────────────────
class DepotCreate(BaseModel):
    code: str
    name: str
    location_lat: float
    location_lng: float
    polygon_geojson: Optional[str] = None


class DepotOut(DepotCreate):
    id: int
    model_config = {"from_attributes": True}


# ── Vehicle ────────────────────────────────────────────────────
class VehicleCreate(BaseModel):
    reg_no: str
    depot_id: int
    status: str = "active"


class VehicleOut(BaseModel):
    id: int
    reg_no: str
    depot_id: int
    status: str
    model_config = {"from_attributes": True}


# ── User ───────────────────────────────────────────────────────
class UserCreate(BaseModel):
    username: str
    password: str
    full_name: str
    role: str
    depot_id: Optional[int] = None
    phone: Optional[str] = None


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    role: Optional[str] = None
    depot_id: Optional[int] = None
    phone: Optional[str] = None


class UserOut(BaseModel):
    id: int
    username: str
    full_name: str
    role: str
    depot_id: Optional[int] = None
    phone: Optional[str] = None
    model_config = {"from_attributes": True}


# ── Stop ───────────────────────────────────────────────────────
class StopCreate(BaseModel):
    name: str
    lat: float
    lng: float


class StopOut(StopCreate):
    id: int
    model_config = {"from_attributes": True}


# ── Route ──────────────────────────────────────────────────────
class RouteStopIn(BaseModel):
    stop_id: int
    sequence: int
    planned_offset_min: int = 0


class RouteCreate(BaseModel):
    code: str
    name: str
    depot_id: int
    stops: List[RouteStopIn] = []


class RouteStopOut(BaseModel):
    stop_id: int
    sequence: int
    planned_offset_min: int
    stop_name: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None


class RouteOut(BaseModel):
    id: int
    code: str
    name: str
    depot_id: int
    stops: List[RouteStopOut] = []
    model_config = {"from_attributes": True}
