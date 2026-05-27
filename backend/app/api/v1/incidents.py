"""
Incident Management endpoints — Module 3: incidents, panic button, audit trail.
"""

from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user
from app.core.rbac import require_roles
from app.database import get_db
from app.models import (
    Incident, IncidentEvent, IncidentSeverity, IncidentStatus,
    IncidentType, User, UserRole,
)
from app.schemas.incident import (
    IncidentCreate, IncidentEventOut, IncidentOut,
    IncidentStatusUpdate, PanicRequest,
)

router = APIRouter(prefix="/incidents", tags=["incidents"])


def _build_incident_out(inc: Incident) -> IncidentOut:
    """Helper to map an Incident ORM object to its Pydantic schema."""
    events = []
    if inc.events:
        events = [
            IncidentEventOut(
                id=e.id, ts=e.ts, actor_id=e.actor_id,
                actor_name=e.actor.full_name if e.actor else None,
                from_status=e.from_status.value if e.from_status else None,
                to_status=e.to_status.value,
                note=e.note,
            )
            for e in inc.events
        ]
    return IncidentOut(
        id=inc.id, type=inc.type.value, severity=inc.severity.value,
        status=inc.status.value, raised_by=inc.raised_by,
        assigned_to=inc.assigned_to, vehicle_id=inc.vehicle_id,
        depot_id=inc.depot_id, description=inc.description,
        created_at=inc.created_at, resolved_at=inc.resolved_at,
        raised_by_name=inc.raised_by_user.full_name if inc.raised_by_user else None,
        assigned_to_name=inc.assigned_to_user.full_name if inc.assigned_to_user else None,
        events=events,
    )


@router.get("/", response_model=List[IncidentOut])
async def list_incidents(
    status: str | None = None,
    depot_id: int | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.ADMIN, UserRole.CONTROL_ROOM,
            UserRole.DEPOT_MANAGER,
        )
    ),
):
    """List incidents, filterable by status and depot."""
    query = select(Incident).options(
        selectinload(Incident.raised_by_user),
        selectinload(Incident.assigned_to_user),
        selectinload(Incident.events).selectinload(IncidentEvent.actor),
    )
    if status:
        query = query.where(Incident.status == IncidentStatus(status))
    if current_user.role == UserRole.DEPOT_MANAGER:
        depot_id = current_user.depot_id
    if depot_id:
        query = query.where(Incident.depot_id == depot_id)

    query = query.order_by(Incident.created_at.desc())
    result = await db.execute(query)
    return [_build_incident_out(i) for i in result.scalars().all()]


@router.get("/{incident_id}", response_model=IncidentOut)
async def get_incident(
    incident_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get a single incident with full audit trail."""
    result = await db.execute(
        select(Incident)
        .options(
            selectinload(Incident.raised_by_user),
            selectinload(Incident.assigned_to_user),
            selectinload(Incident.events).selectinload(IncidentEvent.actor),
        )
        .where(Incident.id == incident_id)
    )
    inc = result.scalar_one_or_none()
    if not inc:
        raise HTTPException(404, "Incident not found")
    return _build_incident_out(inc)


@router.post("/", response_model=IncidentOut, status_code=201)
async def create_incident(
    data: IncidentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.DRIVER, UserRole.DEPOT_MANAGER,
            UserRole.CONTROL_ROOM, UserRole.ADMIN,
        )
    ),
):
    """Raise a new incident (breakdown, accident, complaint)."""
    inc = Incident(
        type=IncidentType(data.type),
        severity=IncidentSeverity(data.severity),
        raised_by=current_user.id,
        vehicle_id=data.vehicle_id,
        depot_id=data.depot_id,
        description=data.description,
    )
    db.add(inc)
    await db.flush()

    # Initial audit event
    event = IncidentEvent(
        incident_id=inc.id,
        actor_id=current_user.id,
        to_status=IncidentStatus.OPEN,
        note=f"Incident raised: {data.description[:100]}",
    )
    db.add(event)
    await db.flush()

    return IncidentOut(
        id=inc.id, type=inc.type.value, severity=inc.severity.value,
        status=inc.status.value, raised_by=inc.raised_by,
        depot_id=inc.depot_id, description=inc.description,
        created_at=inc.created_at, vehicle_id=inc.vehicle_id,
    )


@router.post("/panic", response_model=IncidentOut, status_code=201)
async def panic_button(
    data: PanicRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.DRIVER)),
):
    """
    PANIC BUTTON — auto-generates a P1 incident with location data.
    Only accessible by drivers.
    """
    inc = Incident(
        type=IncidentType.PANIC,
        severity=IncidentSeverity.P1,
        raised_by=current_user.id,
        vehicle_id=data.vehicle_id,
        depot_id=current_user.depot_id or 1,
        description=f"{data.description} | Location: ({data.lat}, {data.lng})",
    )
    db.add(inc)
    await db.flush()

    event = IncidentEvent(
        incident_id=inc.id,
        actor_id=current_user.id,
        to_status=IncidentStatus.OPEN,
        note=f"🚨 PANIC BUTTON pressed at ({data.lat}, {data.lng})",
    )
    db.add(event)
    await db.flush()

    return IncidentOut(
        id=inc.id, type=inc.type.value, severity=inc.severity.value,
        status=inc.status.value, raised_by=inc.raised_by,
        depot_id=inc.depot_id, description=inc.description,
        created_at=inc.created_at, vehicle_id=inc.vehicle_id,
    )


@router.put("/{incident_id}/status", response_model=IncidentOut)
async def update_incident_status(
    incident_id: int,
    data: IncidentStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.DEPOT_MANAGER, UserRole.CONTROL_ROOM, UserRole.ADMIN,
        )
    ),
):
    """
    Transition incident status with a mandatory audit note.
    Flow: Open → Acknowledged → In Progress → Resolved → Closed
    """
    result = await db.execute(
        select(Incident)
        .options(
            selectinload(Incident.raised_by_user),
            selectinload(Incident.assigned_to_user),
            selectinload(Incident.events).selectinload(IncidentEvent.actor),
        )
        .where(Incident.id == incident_id)
    )
    inc = result.scalar_one_or_none()
    if not inc:
        raise HTTPException(404, "Incident not found")

    old_status = inc.status
    new_status = IncidentStatus(data.to_status)

    # Record the transition
    event = IncidentEvent(
        incident_id=inc.id,
        actor_id=current_user.id,
        from_status=old_status,
        to_status=new_status,
        note=data.note,
    )
    db.add(event)

    inc.status = new_status
    if data.assigned_to:
        inc.assigned_to = data.assigned_to
    if new_status == IncidentStatus.RESOLVED:
        inc.resolved_at = datetime.now(timezone.utc)

    await db.flush()
    return _build_incident_out(inc)
