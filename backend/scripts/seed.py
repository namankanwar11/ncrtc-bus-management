"""
NCRTC Seed Script — populates the database with realistic dummy data.

Seeds:
  • 5 NCR depots with polygons
  • 50 vehicles
  • 80 users across all roles
  • 40 bus stops along real NCR corridors
  • 12 routes with ordered stops
  • 7 days of duty rosters
  • 1 day of GPS history (yesterday, ~30 pings per vehicle)
  • Sample incidents
  • CMS notices

Run: python -m scripts.seed
"""

import asyncio
import json
import random
from datetime import date, datetime, time, timedelta, timezone

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

# Bootstrap path so we can import app modules
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.config import settings
from app.core.security import hash_password
from app.database import Base
from app.models import *  # noqa — register all models


# ── Engine ─────────────────────────────────────────────────────
engine = create_async_engine(settings.DATABASE_URL, echo=False)
Session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


# ════════════════════════════════════════════════════════════════
#  DEPOT DATA — 5 real NCR locations
# ════════════════════════════════════════════════════════════════
DEPOTS = [
    {
        "code": "DEP-DLI",
        "name": "New Delhi RRTS Depot",
        "location_lat": 28.6139,
        "location_lng": 77.2090,
        "polygon_geojson": json.dumps({
            "type": "Polygon",
            "coordinates": [[[77.205, 28.610], [77.213, 28.610],
                             [77.213, 28.618], [77.205, 28.618], [77.205, 28.610]]]
        }),
    },
    {
        "code": "DEP-GZB",
        "name": "Ghaziabad Depot",
        "location_lat": 28.6692,
        "location_lng": 77.4538,
        "polygon_geojson": json.dumps({
            "type": "Polygon",
            "coordinates": [[[77.449, 28.665], [77.459, 28.665],
                             [77.459, 28.674], [77.449, 28.674], [77.449, 28.665]]]
        }),
    },
    {
        "code": "DEP-MRT",
        "name": "Meerut South Depot",
        "location_lat": 28.9845,
        "location_lng": 77.7064,
        "polygon_geojson": json.dumps({
            "type": "Polygon",
            "coordinates": [[[77.700, 28.980], [77.713, 28.980],
                             [77.713, 28.990], [77.700, 28.990], [77.700, 28.980]]]
        }),
    },
    {
        "code": "DEP-NDA",
        "name": "Noida Sector-62 Depot",
        "location_lat": 28.6270,
        "location_lng": 77.3650,
        "polygon_geojson": json.dumps({
            "type": "Polygon",
            "coordinates": [[[77.360, 28.623], [77.370, 28.623],
                             [77.370, 28.631], [77.360, 28.631], [77.360, 28.623]]]
        }),
    },
    {
        "code": "DEP-GGN",
        "name": "Gurugram Depot",
        "location_lat": 28.4595,
        "location_lng": 77.0266,
        "polygon_geojson": json.dumps({
            "type": "Polygon",
            "coordinates": [[[77.020, 28.455], [77.033, 28.455],
                             [77.033, 28.464], [77.020, 28.464], [77.020, 28.455]]]
        }),
    },
]


# ════════════════════════════════════════════════════════════════
#  BUS STOPS — 40 real locations along NCR corridors
# ════════════════════════════════════════════════════════════════
STOPS = [
    # Delhi–Meerut RRTS corridor
    ("Sarai Kale Khan", 28.5893, 77.2567),
    ("New Ashok Nagar", 28.5933, 77.3105),
    ("Anand Vihar", 28.6468, 77.3154),
    ("Vaishali", 28.6451, 77.3407),
    ("Sahibabad", 28.6598, 77.3733),
    ("Ghaziabad", 28.6692, 77.4538),
    ("Guldhar", 28.6915, 77.4782),
    ("Duhai", 28.7125, 77.4959),
    ("Muradnagar", 28.7759, 77.4942),
    ("Modi Nagar South", 28.8167, 77.5750),
    ("Modi Nagar North", 28.8365, 77.5893),
    ("Meerut South", 28.9465, 77.6839),
    ("Meerut Central", 28.9845, 77.7064),
    # Noida corridor
    ("Botanical Garden", 28.5643, 77.3340),
    ("Sector 18 Noida", 28.5706, 77.3247),
    ("Sector 52 Noida", 28.5968, 77.3573),
    ("Sector 62 Noida", 28.6270, 77.3650),
    ("Sector 137 Noida", 28.5545, 77.3927),
    ("Pari Chowk", 28.4674, 77.5035),
    ("Knowledge Park", 28.4730, 77.4903),
    # Delhi internal
    ("Kashmere Gate", 28.6671, 77.2284),
    ("Chandni Chowk", 28.6506, 77.2303),
    ("Rajiv Chowk", 28.6328, 77.2197),
    ("Central Sectt.", 28.6147, 77.2116),
    ("Hauz Khas", 28.5494, 77.2001),
    ("Nehru Place", 28.5491, 77.2533),
    ("Lajpat Nagar", 28.5700, 77.2437),
    ("INA", 28.5745, 77.2107),
    # Gurugram corridor
    ("IFFCO Chowk", 28.4729, 77.0726),
    ("MG Road GGN", 28.4796, 77.0757),
    ("Sikanderpur", 28.4825, 77.0935),
    ("Huda City Centre", 28.4594, 77.0726),
    ("Sector 55-56 GGN", 28.4380, 77.0562),
    ("Golf Course Rd", 28.4490, 77.0660),
    ("Sohna Road", 28.4178, 77.0572),
    # Extra stops
    ("Dilshad Garden", 28.6792, 77.3166),
    ("Akshardham", 28.6128, 77.2773),
    ("Karkardooma", 28.6555, 77.3025),
    ("Indraprastha", 28.6182, 77.2490),
    ("Pragati Maidan", 28.6193, 77.2472),
]


# ════════════════════════════════════════════════════════════════
#  ROUTES — 12 routes using stop indices
# ════════════════════════════════════════════════════════════════
ROUTES = [
    ("R-01", "Delhi–Meerut Express", 0, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]),
    ("R-02", "Delhi–Ghaziabad Shuttle", 0, [0, 1, 2, 3, 4, 5]),
    ("R-03", "Ghaziabad–Meerut Direct", 1, [5, 6, 7, 8, 9, 10, 11, 12]),
    ("R-04", "Noida City Link", 3, [13, 14, 15, 16, 17, 18, 19]),
    ("R-05", "Delhi Blue Line Feeder", 0, [20, 21, 22, 23, 24]),
    ("R-06", "Delhi South Loop", 0, [23, 24, 25, 26, 27]),
    ("R-07", "Gurugram Rapid Link", 4, [28, 29, 30, 31, 32, 33, 34]),
    ("R-08", "Noida–Greater Noida", 3, [16, 17, 18, 19]),
    ("R-09", "East Delhi Connector", 0, [35, 36, 37, 38, 39]),
    ("R-10", "Delhi–Noida Trans", 0, [22, 36, 1, 13, 14]),
    ("R-11", "Meerut City Circular", 2, [10, 11, 12]),
    ("R-12", "Gurugram South Ext.", 4, [31, 32, 33, 34]),
]


# ════════════════════════════════════════════════════════════════
#  REALISTIC GPS PATH SEGMENTS — for history generation
#  ~30 waypoints traced along Delhi–Meerut NH-58
# ════════════════════════════════════════════════════════════════
GPS_PATH_DELHI_MEERUT = [
    (28.5893, 77.2567), (28.5933, 77.2700), (28.5971, 77.2850),
    (28.6010, 77.2990), (28.6050, 77.3050), (28.6130, 77.3105),
    (28.6250, 77.3120), (28.6370, 77.3150), (28.6451, 77.3154),
    (28.6451, 77.3300), (28.6451, 77.3407), (28.6530, 77.3600),
    (28.6598, 77.3733), (28.6650, 77.3900), (28.6692, 77.4100),
    (28.6692, 77.4300), (28.6692, 77.4538), (28.6800, 77.4650),
    (28.6915, 77.4782), (28.7000, 77.4850), (28.7125, 77.4959),
    (28.7400, 77.4950), (28.7759, 77.4942), (28.8000, 77.5200),
    (28.8167, 77.5750), (28.8365, 77.5893), (28.8800, 77.6300),
    (28.9200, 77.6600), (28.9465, 77.6839), (28.9845, 77.7064),
]

GPS_PATH_NOIDA = [
    (28.5643, 77.3340), (28.5680, 77.3300), (28.5706, 77.3247),
    (28.5750, 77.3300), (28.5800, 77.3400), (28.5900, 77.3500),
    (28.5968, 77.3573), (28.6100, 77.3600), (28.6270, 77.3650),
    (28.6200, 77.3700), (28.5800, 77.3800), (28.5545, 77.3927),
    (28.5200, 77.4200), (28.4900, 77.4500), (28.4674, 77.5035),
]

GPS_PATH_GURUGRAM = [
    (28.4729, 77.0726), (28.4760, 77.0740), (28.4796, 77.0757),
    (28.4810, 77.0830), (28.4825, 77.0935), (28.4700, 77.0850),
    (28.4594, 77.0726), (28.4500, 77.0650), (28.4380, 77.0562),
    (28.4430, 77.0600), (28.4490, 77.0660), (28.4300, 77.0580),
    (28.4178, 77.0572),
]

GPS_PATHS = [GPS_PATH_DELHI_MEERUT, GPS_PATH_NOIDA, GPS_PATH_GURUGRAM]


# ════════════════════════════════════════════════════════════════
#  NAME POOLS
# ════════════════════════════════════════════════════════════════
FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh",
    "Ayaan", "Krishna", "Ishaan", "Shaurya", "Atharv", "Advik", "Pranav",
    "Advait", "Dhruv", "Kabir", "Ritvik", "Aarush", "Kian",
    "Ananya", "Diya", "Myra", "Sara", "Aadhya", "Isha", "Riya",
    "Priya", "Kavya", "Neha", "Tanvi", "Pooja", "Simran", "Meera",
    "Kritika", "Bhavna", "Deepa", "Garima", "Harshita", "Juhi",
]

LAST_NAMES = [
    "Sharma", "Verma", "Singh", "Kumar", "Gupta", "Mehta", "Jain",
    "Agarwal", "Patel", "Chauhan", "Yadav", "Rajput", "Saxena",
    "Tiwari", "Mishra", "Pandey", "Dubey", "Srivastava", "Kapoor", "Malhotra",
]


async def seed():
    """Main seed function — idempotent (skips if data exists)."""
    async with engine.begin() as conn:
        # Enable PostGIS extension
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)

    async with Session() as db:
        # Idempotency check
        existing = await db.execute(select(Depot))
        if existing.scalars().first():
            print("⚡ Database already seeded — skipping.")
            return

        print("🌱 Seeding NCRTC Bus Management System...")

        # ── 1. Depots ──────────────────────────────────────────
        depot_objs = []
        for d in DEPOTS:
            depot = Depot(**d)
            db.add(depot)
            depot_objs.append(depot)
        await db.flush()
        print(f"   ✅ {len(depot_objs)} depots created")

        # ── 2. Stops ───────────────────────────────────────────
        stop_objs = []
        for name, lat, lng in STOPS:
            stop = Stop(name=name, lat=lat, lng=lng)
            db.add(stop)
            stop_objs.append(stop)
        await db.flush()
        print(f"   ✅ {len(stop_objs)} stops created")

        # ── 3. Routes ──────────────────────────────────────────
        route_objs = []
        for code, name, depot_idx, stop_indices in ROUTES:
            route = Route(
                code=code, name=name, depot_id=depot_objs[depot_idx].id
            )
            db.add(route)
            await db.flush()
            for seq, stop_idx in enumerate(stop_indices, 1):
                rs = RouteStop(
                    route_id=route.id,
                    stop_id=stop_objs[stop_idx].id,
                    sequence=seq,
                    planned_offset_min=seq * 5,
                )
                db.add(rs)
            route_objs.append(route)
        await db.flush()
        print(f"   ✅ {len(route_objs)} routes created")

        # ── 4. Vehicles (50) ───────────────────────────────────
        vehicle_objs = []
        for i in range(50):
            depot = depot_objs[i % len(depot_objs)]
            vehicle = Vehicle(
                reg_no=f"DL{random.randint(1,17):02d}-{random.choice('ABCDEFGHJKLMNPRSTUVWXYZ')}{random.choice('ABCDEFGHJKLMNPRSTUVWXYZ')}-{random.randint(1000,9999)}",
                depot_id=depot.id,
                status=VehicleStatus.ACTIVE,
            )
            db.add(vehicle)
            vehicle_objs.append(vehicle)
        await db.flush()
        print(f"   ✅ {len(vehicle_objs)} vehicles created")

        # ── 5. Users (80) ──────────────────────────────────────
        user_objs = []
        default_pw = hash_password("password123")
        role_dist = (
            [(UserRole.DRIVER, 50)]
            + [(UserRole.DEPOT_MANAGER, 10)]
            + [(UserRole.CONTROL_ROOM, 8)]
            + [(UserRole.ADMIN, 7)]
            + [(UserRole.EXECUTIVE, 5)]
        )
        user_idx = 0
        for role, count in role_dist:
            for j in range(count):
                fname = FIRST_NAMES[user_idx % len(FIRST_NAMES)]
                lname = LAST_NAMES[user_idx % len(LAST_NAMES)]
                depot = depot_objs[user_idx % len(depot_objs)]
                user = User(
                    username=f"{fname.lower()}.{lname.lower()}{user_idx}",
                    password_hash=default_pw,
                    full_name=f"{fname} {lname}",
                    role=role,
                    depot_id=depot.id if role != UserRole.EXECUTIVE else None,
                    phone=f"+91-{random.randint(70000,99999)}{random.randint(10000,99999)}",
                )
                db.add(user)
                user_objs.append(user)
                user_idx += 1
        await db.flush()
        print(f"   ✅ {len(user_objs)} users created (pw: password123)")

        # ── 6. Duty Rosters (7 days) ──────────────────────────
        drivers = [u for u in user_objs if u.role == UserRole.DRIVER]
        today = date.today()
        duty_count = 0
        for day_offset in range(-6, 1):
            d = today + timedelta(days=day_offset)
            for i, driver in enumerate(drivers[:30]):  # 30 active duties/day
                vehicle = vehicle_objs[i % len(vehicle_objs)]
                route = route_objs[i % len(route_objs)]
                shift_start = time(6 + (i % 3) * 4, 0)  # 06:00, 10:00, 14:00
                shift_end = time(shift_start.hour + 4, 0)
                status = DutyStatus.COMPLETED if day_offset < 0 else DutyStatus.SCHEDULED
                duty = Duty(
                    date=d,
                    vehicle_id=vehicle.id,
                    driver_id=driver.id,
                    conductor_id=None,
                    route_id=route.id,
                    start_time=shift_start,
                    end_time=shift_end,
                    status=status,
                    ack_at=datetime.now() if status == DutyStatus.COMPLETED else None,
                )
                db.add(duty)
                duty_count += 1
        await db.flush()
        print(f"   ✅ {duty_count} duties created (7-day roster)")

        # ── 7. GPS History (yesterday, 30 pings per vehicle) ──
        yesterday = datetime.combine(
            today - timedelta(days=1),
            time(6, 0),
        )
        gps_count = 0
        for i, vehicle in enumerate(vehicle_objs[:15]):  # 15 vehicles with history
            path = GPS_PATHS[i % len(GPS_PATHS)]
            for step_idx, (lat, lng) in enumerate(path):
                ts = yesterday + timedelta(minutes=step_idx * 3)
                ping = GpsPing(
                    vehicle_id=vehicle.id,
                    ts=ts,
                    lat=lat + random.uniform(-0.001, 0.001),
                    lng=lng + random.uniform(-0.001, 0.001),
                    speed_kmh=round(random.uniform(15, 55), 1),
                    ignition_on=True,
                )
                db.add(ping)
                gps_count += 1
        await db.flush()
        print(f"   ✅ {gps_count} GPS pings created (yesterday's history)")

        # ── 8. Sample Incidents ────────────────────────────────
        incidents_data = [
            (IncidentType.BREAKDOWN, IncidentSeverity.P2, "Engine overheating on NH-58 near Muradnagar"),
            (IncidentType.ACCIDENT, IncidentSeverity.P1, "Minor collision at Anand Vihar intersection"),
            (IncidentType.COMPLAINT, IncidentSeverity.P3, "Passenger complaint about AC not working"),
            (IncidentType.PANIC, IncidentSeverity.P1, "Driver panic button pressed near Ghaziabad depot"),
            (IncidentType.BREAKDOWN, IncidentSeverity.P2, "Flat tire on Noida Expressway"),
            (IncidentType.COMPLAINT, IncidentSeverity.P3, "Schedule delay complaint from commuter"),
        ]
        for itype, sev, desc in incidents_data:
            driver = random.choice(drivers)
            inc = Incident(
                type=itype,
                severity=sev,
                raised_by=driver.id,
                depot_id=driver.depot_id,
                vehicle_id=random.choice(vehicle_objs).id,
                description=desc,
            )
            db.add(inc)
            await db.flush()
            # Add opening event
            event = IncidentEvent(
                incident_id=inc.id,
                actor_id=driver.id,
                to_status=IncidentStatus.OPEN,
                note=f"Incident raised: {desc[:80]}",
            )
            db.add(event)
        await db.flush()
        print(f"   ✅ {len(incidents_data)} sample incidents created")

        # ── 9. CMS Notices ─────────────────────────────────────
        admin_user = next(u for u in user_objs if u.role == UserRole.ADMIN)
        notices_data = [
            ("System Maintenance Notice", "The NCRTC tracking system will undergo scheduled maintenance on Saturday 3 AM–5 AM IST. All services will be temporarily unavailable.", None, None),
            ("New Safety Protocol", "All drivers must complete the updated safety checklist before starting their shift. Non-compliance will be reported.", "driver", None),
            ("Depot Meeting — Ghaziabad", "Mandatory depot meeting scheduled for Monday 9 AM. All Ghaziabad depot staff must attend.", None, 2),
            ("Route R-01 Update", "Route R-01 (Delhi–Meerut Express) has been extended with an additional stop at Modi Nagar North. Updated schedules are effective immediately.", None, None),
            ("Monsoon Preparedness", "With monsoon season approaching, ensure all vehicles have been checked for proper drainage, wipers, and tire tread depth.", "driver", None),
        ]
        for title, body, target_role, depot_idx in notices_data:
            notice = Notice(
                title=title,
                body=body,
                target_role=target_role,
                target_depot_id=depot_objs[depot_idx].id if depot_idx else None,
                created_by=admin_user.id,
            )
            db.add(notice)
        await db.flush()
        print(f"   ✅ {len(notices_data)} CMS notices created")

        await db.commit()
        print("\n🎉 Seed complete! Database is ready.")
        print("   Default login: any username from the seed with password 'password123'")
        print("   Example: username='aarav.sharma0' password='password123'")


if __name__ == "__main__":
    asyncio.run(seed())
