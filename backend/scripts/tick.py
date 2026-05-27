import asyncio
import math
import random
from datetime import datetime, time, timezone

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import selectinload

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.config import settings
from app.models import (
    Duty, DutyStatus, GpsPing, Route, RouteStop, Stop, Vehicle, VehicleStatus,
)

engine = create_async_engine(settings.DATABASE_URL, echo=False)
Session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

# ── Track each vehicle's progress along its route ──────────────
# vehicle_id -> {"route_stops": [(lat, lng), ...], "current_index": int, "direction": 1|-1}
vehicle_state: dict = {}


def interpolate(p1: tuple, p2: tuple, fraction: float) -> tuple:
    """Linear interpolation between two (lat, lng) points."""
    return (
        p1[0] + (p2[0] - p1[0]) * fraction,
        p1[1] + (p2[1] - p1[1]) * fraction,
    )


def add_noise(lat: float, lng: float) -> tuple:
    """Add small GPS noise for realism (±50 meters)."""
    return (
        lat + random.uniform(-0.0005, 0.0005),
        lng + random.uniform(-0.0005, 0.0005),
    )


async def get_active_vehicles(db: AsyncSession) -> list:
    """
    Find vehicles with a duty that covers the current time.
    Returns list of (Vehicle, Route, [stop coords]).
    """
    now = datetime.now()
    current_time = now.time()

    result = await db.execute(
        select(Duty)
        .options(
            selectinload(Duty.vehicle),
            selectinload(Duty.route)
            .selectinload(Route.route_stops)
            .selectinload(RouteStop.stop),
        )
        .where(
            Duty.status.in_([
                DutyStatus.SCHEDULED,
                DutyStatus.ACKNOWLEDGED,
                DutyStatus.IN_PROGRESS,
            ]),
        )
    )
    duties = result.scalars().all()

    active = []
    for duty in duties:
        if not duty.vehicle or not duty.route:
            continue
        if duty.vehicle.status != VehicleStatus.ACTIVE:
            continue

        # Get ordered stop coordinates
        route_stops = sorted(duty.route.route_stops, key=lambda rs: rs.sequence)
        coords = [(rs.stop.lat, rs.stop.lng) for rs in route_stops if rs.stop]

        if len(coords) >= 2:
            active.append((duty.vehicle, duty.route, coords))

    return active


async def tick_once(db: AsyncSession):
    """Execute a single tick: move all active vehicles forward."""
    active = await get_active_vehicles(db)

    if not active:
        print(f"  ⏸  No active vehicles at {datetime.now().strftime('%H:%M:%S')}")
        return

    now = datetime.now()

    for vehicle, route, coords in active:
        vid = vehicle.id

        # Initialize state if needed
        if vid not in vehicle_state:
            vehicle_state[vid] = {
                "coords": coords,
                "index": 0,
                "fraction": 0.0,
                "direction": 1,  # 1 = forward, -1 = reverse
            }

        state = vehicle_state[vid]
        state["coords"] = coords  # Update in case route changed

        # Advance the vehicle along the route
        state["fraction"] += random.uniform(0.3, 0.7)

        if state["fraction"] >= 1.0:
            state["fraction"] = 0.0
            state["index"] += state["direction"]

            # Bounce at endpoints
            if state["index"] >= len(coords) - 1:
                state["index"] = len(coords) - 2
                state["direction"] = -1
            elif state["index"] < 0:
                state["index"] = 0
                state["direction"] = 1

        # Calculate position
        idx = state["index"]
        next_idx = min(idx + 1, len(coords) - 1) if state["direction"] == 1 else max(idx - 1, 0)
        lat, lng = interpolate(coords[idx], coords[next_idx], state["fraction"])
        lat, lng = add_noise(lat, lng)

        # Calculate speed (higher between stops, slower near stops)
        speed = round(random.uniform(20, 50) * (0.3 + 0.7 * state["fraction"]), 1)

        ping = GpsPing(
            vehicle_id=vid,
            ts=now,
            lat=round(lat, 6),
            lng=round(lng, 6),
            speed_kmh=speed,
            ignition_on=True,
        )
        db.add(ping)

    await db.commit()
    print(f"  📡 Tick @ {now.strftime('%H:%M:%S')} UTC — {len(active)} vehicles updated")


async def run():
    """Main loop — tick every N seconds forever."""
    interval = settings.TICK_INTERVAL_SECONDS
    print(f"🚌 NCRTC Tick Script started (interval: {interval}s)")
    print(f"   Simulating live GPS for active vehicles...\n")

    while True:
        try:
            async with Session() as db:
                await tick_once(db)
        except Exception as e:
            print(f"  ❌ Tick error: {e}")

        await asyncio.sleep(interval)


if __name__ == "__main__":
    asyncio.run(run())
