"""
Scheduling endpoints — Module 2: duty roster management.
"""

from datetime import date, datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user
from app.core.rbac import require_roles
from app.database import get_db
from app.models import Duty, DutyStatus, User, UserRole, Vehicle, Route
from app.schemas.scheduling import DutyCreate, DutyOut, DutyAck

router = APIRouter(prefix="/scheduling", tags=["scheduling"])


@router.get("/duties", response_model=List[DutyOut])
async def list_duties(
    target_date: str | None = Query(None, description="YYYY-MM-DD"),
    depot_id: int | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.ADMIN, UserRole.DEPOT_MANAGER,
            UserRole.CONTROL_ROOM, UserRole.EXECUTIVE,
        )
    ),
):
    """
    List duties. Depot managers see only their depot's duties.
    Optionally filter by date and depot.
    """
    query = (
        select(Duty)
        .options(
            selectinload(Duty.driver),
            selectinload(Duty.vehicle),
            selectinload(Duty.route),
        )
    )

    if target_date:
        try:
            d = datetime.strptime(target_date, "%Y-%m-%d").date()
        except ValueError:
            raise HTTPException(400, "Invalid date format")
        query = query.where(Duty.date == d)

    # Depot managers can only see their depot
    if current_user.role == UserRole.DEPOT_MANAGER:
        depot_id = current_user.depot_id

    if depot_id:
        query = query.join(Vehicle).where(Vehicle.depot_id == depot_id)

    query = query.order_by(Duty.date, Duty.start_time)
    result = await db.execute(query)
    duties = result.scalars().all()

    return [
        DutyOut(
            id=d.id, date=d.date,
            vehicle_id=d.vehicle_id, driver_id=d.driver_id,
            conductor_id=d.conductor_id, route_id=d.route_id,
            start_time=d.start_time, end_time=d.end_time,
            status=d.status.value, ack_at=d.ack_at,
            driver_name=d.driver.full_name if d.driver else None,
            vehicle_reg_no=d.vehicle.reg_no if d.vehicle else None,
            route_code=d.route.code if d.route else None,
        )
        for d in duties
    ]


@router.post("/duties", response_model=DutyOut, status_code=201)
async def create_duty(
    data: DutyCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.DEPOT_MANAGER)),
):
    """Create a new duty assignment."""
    duty = Duty(
        date=data.date,
        vehicle_id=data.vehicle_id,
        driver_id=data.driver_id,
        conductor_id=data.conductor_id,
        route_id=data.route_id,
        start_time=data.start_time,
        end_time=data.end_time,
    )
    db.add(duty)
    await db.flush()
    return DutyOut(
        id=duty.id, date=duty.date,
        vehicle_id=duty.vehicle_id, driver_id=duty.driver_id,
        conductor_id=duty.conductor_id, route_id=duty.route_id,
        start_time=duty.start_time, end_time=duty.end_time,
        status=duty.status.value, ack_at=duty.ack_at,
    )


@router.get("/my-duties", response_model=List[DutyOut])
async def get_my_duties(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Driver endpoint — get all duties assigned to the current user."""
    query = (
        select(Duty)
        .options(selectinload(Duty.vehicle), selectinload(Duty.route))
        .where(Duty.driver_id == current_user.id)
        .order_by(Duty.date.desc(), Duty.start_time)
    )
    result = await db.execute(query)
    duties = result.scalars().all()

    return [
        DutyOut(
            id=d.id, date=d.date,
            vehicle_id=d.vehicle_id, driver_id=d.driver_id,
            conductor_id=d.conductor_id, route_id=d.route_id,
            start_time=d.start_time, end_time=d.end_time,
            status=d.status.value, ack_at=d.ack_at,
            vehicle_reg_no=d.vehicle.reg_no if d.vehicle else None,
            route_code=d.route.code if d.route else None,
        )
        for d in duties
    ]


@router.post("/duties/acknowledge", response_model=DutyOut)
async def acknowledge_duty(
    ack: DutyAck,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.DRIVER)),
):
    """Driver taps to acknowledge a scheduled duty."""
    duty = await db.get(Duty, ack.duty_id)
    if not duty:
        raise HTTPException(404, "Duty not found")
    if duty.driver_id != current_user.id:
        raise HTTPException(403, "This duty is not assigned to you")
    if duty.status != DutyStatus.SCHEDULED:
        raise HTTPException(400, f"Cannot acknowledge a duty in '{duty.status}' state")

    duty.status = DutyStatus.ACKNOWLEDGED
    duty.ack_at = datetime.utcnow()
    await db.flush()

    return DutyOut(
        id=duty.id, date=duty.date,
        vehicle_id=duty.vehicle_id, driver_id=duty.driver_id,
        conductor_id=duty.conductor_id, route_id=duty.route_id,
        start_time=duty.start_time, end_time=duty.end_time,
        status=duty.status.value, ack_at=duty.ack_at,
    )
