from datetime import datetime, timedelta, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user
from app.core.rbac import require_roles
from app.database import get_db
from app.models import (
    Duty, DutyStatus, GpsPing, Route, User, UserRole, Vehicle,
)
from app.schemas.avls import GpsPingOut, VehicleDetail, VehicleLive

router = APIRouter(prefix="/avls", tags=["avls"])


@router.get("/live", response_model=List[VehicleLive])
async def get_live_vehicles(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.CONTROL_ROOM, UserRole.DEPOT_MANAGER,
            UserRole.ADMIN, UserRole.EXECUTIVE,
        )
    ),
):
    """
    Return the latest GPS ping for every active vehicle.
    Depot managers see only their depot's vehicles.
    Control room / admin / executive see all.
    """
    # Subquery: latest ping per vehicle
    latest_sq = (
        select(
            GpsPing.vehicle_id,
            func.max(GpsPing.ts).label("max_ts"),
        )
        .group_by(GpsPing.vehicle_id)
        .subquery()
    )

    query = (
        select(GpsPing, Vehicle)
        .join(latest_sq, and_(
            GpsPing.vehicle_id == latest_sq.c.vehicle_id,
            GpsPing.ts == latest_sq.c.max_ts,
        ))
        .join(Vehicle, GpsPing.vehicle_id == Vehicle.id)
    )

    # Scope to depot for depot managers
    if current_user.role == UserRole.DEPOT_MANAGER:
        query = query.where(Vehicle.depot_id == current_user.depot_id)

    result = await db.execute(query)
    rows = result.all()

    vehicles = []
    for ping, vehicle in rows:
        # Try to find the current duty to get driver/route info
        duty_q = await db.execute(
            select(Duty)
            .options(selectinload(Duty.driver), selectinload(Duty.route))
            .where(
                Duty.vehicle_id == vehicle.id,
                Duty.status.in_([
                    DutyStatus.ACKNOWLEDGED, DutyStatus.IN_PROGRESS,
                ]),
            )
            .limit(1)
        )
        duty = duty_q.scalar_one_or_none()

        vehicles.append(VehicleLive(
            vehicle_id=vehicle.id,
            reg_no=vehicle.reg_no,
            lat=ping.lat,
            lng=ping.lng,
            speed_kmh=ping.speed_kmh,
            ignition_on=ping.ignition_on,
            ts=ping.ts,
            driver_name=duty.driver.full_name if duty else None,
            route_code=duty.route.code if duty else None,
            route_name=duty.route.name if duty else None,
        ))

    return vehicles


@router.get("/vehicle/{vehicle_id}", response_model=VehicleDetail)
async def get_vehicle_detail(
    vehicle_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Side-panel detail: vehicle info + last 30 minutes of GPS pings.
    """
    vehicle = await db.get(Vehicle, vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    # Get depot name
    from app.models import Depot
    depot = await db.get(Depot, vehicle.depot_id)

    # Last 30 minutes of pings
    cutoff = datetime.utcnow() - timedelta(minutes=30)
    pings_q = await db.execute(
        select(GpsPing)
        .where(GpsPing.vehicle_id == vehicle_id, GpsPing.ts >= cutoff)
        .order_by(GpsPing.ts)
    )
    pings = pings_q.scalars().all()

    # Current duty
    duty_q = await db.execute(
        select(Duty)
        .options(selectinload(Duty.driver), selectinload(Duty.route))
        .where(Duty.vehicle_id == vehicle_id)
        .order_by(desc(Duty.date))
        .limit(1)
    )
    duty = duty_q.scalar_one_or_none()

    return VehicleDetail(
        vehicle_id=vehicle.id,
        reg_no=vehicle.reg_no,
        depot_name=depot.name if depot else "Unknown",
        driver_name=duty.driver.full_name if duty else None,
        route_code=duty.route.code if duty else None,
        route_name=duty.route.name if duty else None,
        recent_pings=[GpsPingOut.model_validate(p) for p in pings],
    )


@router.get("/history/{vehicle_id}", response_model=List[GpsPingOut])
async def get_vehicle_history(
    vehicle_id: int,
    date: str = Query(..., description="Date in YYYY-MM-DD format"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Full GPS trail for a vehicle on a given date (history view).
    """
    try:
        target_date = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format")

    start = datetime.combine(target_date, datetime.min.time())
    end = datetime.combine(target_date, datetime.max.time())

    result = await db.execute(
        select(GpsPing)
        .where(
            GpsPing.vehicle_id == vehicle_id,
            GpsPing.ts >= start,
            GpsPing.ts <= end,
        )
        .order_by(GpsPing.ts)
    )
    return [GpsPingOut.model_validate(p) for p in result.scalars().all()]
