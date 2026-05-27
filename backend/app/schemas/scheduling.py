"""Scheduling schemas — duty roster management."""

from datetime import date, datetime, time
from typing import Optional
from pydantic import BaseModel


class DutyCreate(BaseModel):
    date: date
    vehicle_id: int
    driver_id: int
    conductor_id: Optional[int] = None
    route_id: int
    start_time: time
    end_time: time


class DutyOut(BaseModel):
    id: int
    date: date
    vehicle_id: int
    driver_id: int
    conductor_id: Optional[int] = None
    route_id: int
    start_time: time
    end_time: time
    status: str
    ack_at: Optional[datetime] = None
    # Enriched fields
    driver_name: Optional[str] = None
    vehicle_reg_no: Optional[str] = None
    route_code: Optional[str] = None
    model_config = {"from_attributes": True}


class DutyAck(BaseModel):
    """Driver acknowledges their duty assignment."""
    duty_id: int
