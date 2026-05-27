"""
Admin endpoints — master data CRUD for depots, vehicles, users, stops, routes.
Only accessible by ADMIN role.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.rbac import require_roles
from app.core.security import hash_password
from app.database import get_db
from app.models import (
    Depot, Route, RouteStop, Stop, User, UserRole, Vehicle,
)
from app.schemas.admin import (
    DepotCreate, DepotOut,
    RouteCreate, RouteOut, RouteStopOut,
    StopCreate, StopOut,
    UserCreate, UserOut, UserUpdate,
    VehicleCreate, VehicleOut,
)

router = APIRouter(prefix="/admin", tags=["admin"])


# ── Depots ─────────────────────────────────────────────────────

@router.get("/depots", response_model=List[DepotOut])
async def list_depots(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.CONTROL_ROOM, UserRole.EXECUTIVE)),
):
    result = await db.execute(select(Depot))
    return [DepotOut.model_validate(d) for d in result.scalars().all()]


@router.post("/depots", response_model=DepotOut, status_code=201)
async def create_depot(
    data: DepotCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    depot = Depot(**data.model_dump())
    db.add(depot)
    await db.flush()
    return DepotOut.model_validate(depot)


# ── Vehicles ───────────────────────────────────────────────────

@router.get("/vehicles", response_model=List[VehicleOut])
async def list_vehicles(
    depot_id: int | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.DEPOT_MANAGER, UserRole.CONTROL_ROOM)),
):
    query = select(Vehicle)
    if depot_id:
        query = query.where(Vehicle.depot_id == depot_id)
    result = await db.execute(query)
    return [VehicleOut.model_validate(v) for v in result.scalars().all()]


@router.post("/vehicles", response_model=VehicleOut, status_code=201)
async def create_vehicle(
    data: VehicleCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    vehicle = Vehicle(**data.model_dump())
    db.add(vehicle)
    await db.flush()
    return VehicleOut.model_validate(vehicle)


# ── Users ──────────────────────────────────────────────────────

@router.get("/users", response_model=List[UserOut])
async def list_users(
    role: str | None = None,
    depot_id: int | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    query = select(User)
    if role:
        query = query.where(User.role == role)
    if depot_id:
        query = query.where(User.depot_id == depot_id)
    result = await db.execute(query)
    return [UserOut.model_validate(u) for u in result.scalars().all()]


@router.post("/users", response_model=UserOut, status_code=201)
async def create_user(
    data: UserCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    user = User(
        username=data.username,
        password_hash=hash_password(data.password),
        full_name=data.full_name,
        role=UserRole(data.role),
        depot_id=data.depot_id,
        phone=data.phone,
    )
    db.add(user)
    await db.flush()
    return UserOut.model_validate(user)


@router.put("/users/{user_id}", response_model=UserOut)
async def update_user(
    user_id: int,
    data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        if field == "role":
            setattr(user, field, UserRole(value))
        else:
            setattr(user, field, value)
    await db.flush()
    return UserOut.model_validate(user)


# ── Stops ──────────────────────────────────────────────────────

@router.get("/stops", response_model=List[StopOut])
async def list_stops(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    result = await db.execute(select(Stop))
    return [StopOut.model_validate(s) for s in result.scalars().all()]


@router.post("/stops", response_model=StopOut, status_code=201)
async def create_stop(
    data: StopCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    stop = Stop(**data.model_dump())
    db.add(stop)
    await db.flush()
    return StopOut.model_validate(stop)


# ── Routes ─────────────────────────────────────────────────────

@router.get("/routes", response_model=List[RouteOut])
async def list_routes(
    depot_id: int | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.DEPOT_MANAGER)),
):
    query = select(Route).options(
        selectinload(Route.route_stops).selectinload(RouteStop.stop)
    )
    if depot_id:
        query = query.where(Route.depot_id == depot_id)
    result = await db.execute(query)
    routes = result.scalars().all()

    out = []
    for r in routes:
        stops = [
            RouteStopOut(
                stop_id=rs.stop_id,
                sequence=rs.sequence,
                planned_offset_min=rs.planned_offset_min,
                stop_name=rs.stop.name,
                lat=rs.stop.lat,
                lng=rs.stop.lng,
            )
            for rs in r.route_stops
        ]
        out.append(RouteOut(
            id=r.id, code=r.code, name=r.name,
            depot_id=r.depot_id, stops=stops,
        ))
    return out


@router.post("/routes", response_model=RouteOut, status_code=201)
async def create_route(
    data: RouteCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    route = Route(code=data.code, name=data.name, depot_id=data.depot_id)
    db.add(route)
    await db.flush()

    for s in data.stops:
        rs = RouteStop(
            route_id=route.id,
            stop_id=s.stop_id,
            sequence=s.sequence,
            planned_offset_min=s.planned_offset_min,
        )
        db.add(rs)
    await db.flush()

    return RouteOut(id=route.id, code=route.code, name=route.name, depot_id=route.depot_id)
