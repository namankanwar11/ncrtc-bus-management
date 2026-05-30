# NCRTC Bus Management System

A full-stack fleet management system for the NCR Transport Corporation feeder bus network around the Delhi-NCR rapid-rail corridor. Built as a capstone project.

The system tracks live bus locations on a map, manages daily driver-vehicle scheduling, handles on-road incidents with severity-based triage, and pushes broadcast notices from admin to drivers.

## Team Size

**1 member** — solo project.

---

## Modules

| Module | What It Does | Who Uses It |
|:---|:---|:---|
| **AVLS** | Live map of all buses + history view of past trips | Control room, depot managers |
| **Scheduling** | Create routes; assign drivers to vehicles for the day | Depot managers, admins |
| **IMS** | Raise and resolve incidents (breakdown, complaint, panic) | Anyone can raise; managers triage |
| **CMS** | Publish notices that show up on the driver app | Admin publishes; drivers read |

## Tech Stack

| Layer | Technology |
|:---|:---|
| Backend | Python 3.12, FastAPI, SQLAlchemy (Async), Alembic |
| Database | PostgreSQL 16 + PostGIS |
| Frontend | React 18 (Vite), TypeScript, TailwindCSS, React Query |
| Maps | Leaflet + React-Leaflet |
| DevOps | Docker Compose, GitHub Actions CI/CD |

### Why FastAPI Instead of Spring Boot

The project brief lists both Spring Boot and FastAPI as approved backend frameworks. I went with FastAPI because of three practical reasons: first, its built-in async support handles concurrent GPS telemetry writes without blocking threads. Second, it auto-generates interactive Swagger docs at `/docs` which makes the API demo straightforward for evaluators. Third, the development speed is significantly faster for a solo project since there is no boilerplate XML configuration or annotation overhead that Spring requires. The trade-off is that Python is slower at raw throughput than Java, but for a fleet of ~50-100 simulated vehicles, this is a non-issue.

---

## Quickstart

You need **Docker** installed. That's it.

```bash
# 1. Clone
git clone https://github.com/namankanwar11/ncrtc-bus-management.git
cd ncrtc-bus-management

# 2. Start everything (DB, backend, frontend)
docker compose up --build -d

# 3. Run database migrations
docker compose exec backend alembic upgrade head

# 4. Seed dummy data (depots, vehicles, users, routes, duties, GPS history, incidents, notices)
docker compose run --rm seed

# 5. Start the live GPS simulator
docker compose up tick -d
```

Open your browser:
- **Web App**: [http://localhost:3000](http://localhost:3000)
- **API Docs (Swagger)**: [http://localhost:8000/docs](http://localhost:8000/docs)

To stop everything:
```bash
docker compose down
```

---

## Demo Credentials

All seeded users share the password **`password123`**. The login page has **Quick Login** buttons for fast role-switching during a demo.

| Role | Username | What They See |
|:---|:---|:---|
| **Admin** | `kavya.patel68` | Full access: live map, roster, incidents, publish notices, manage users/vehicles/routes |
| **Depot Manager** | `shaurya.yadav50` | Same pages but data is sandboxed to their depot only. Cannot publish notices or create vehicles. |
| **Control Room** | `ananya.sharma60` | God-mode on the live map. Sees all buses from all depots. Can triage incidents across the system. |
| **Driver** | `aarav.sharma0` | Mobile-optimized portal: today's duty, acknowledge button, panic button, read notices. |
| **Executive** | `bhavna.pandey75` | Read-only dashboard. Can view stats and reports but cannot modify anything. |

---

## 5 Roles (RBAC)

The system uses Role-Based Access Control enforced at the API layer via FastAPI dependency injection (`backend/app/core/rbac.py`). Each endpoint declares which roles can call it using `@require_roles()`.

- **Driver**: Sees today's duty, taps acknowledge, has a one-tap panic button that instantly creates a P1 incident, reads notices pushed by admin.
- **Depot Manager**: Assigns drivers to vehicles on the daily roster. Sees only their depot's buses on the map. Handles incidents raised from their depot.
- **Control Room Operator**: Full visibility across all depots on the live AVLS map. Responds to alerts, assigns serious incidents.
- **Admin**: Everything a depot manager can do, plus: publish CMS notices, register new vehicles/routes/depots, manage user accounts.
- **Executive**: Read-only access to the dashboard. Can view aggregated data but all write operations are blocked by the RBAC layer.

---

## Project Structure

```
ncrtc-bus-management/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # FastAPI route handlers (avls, scheduling, incidents, notices, admin, auth)
│   │   ├── core/            # Security (JWT, bcrypt), RBAC decorator
│   │   ├── models/          # SQLAlchemy ORM models (User, Vehicle, Duty, Incident, Notice, GpsPing...)
│   │   ├── schemas/         # Pydantic request/response schemas
│   │   ├── services/        # Business logic layer
│   │   ├── config.py        # Environment variable loading
│   │   ├── database.py      # Async DB session factory
│   │   └── main.py          # FastAPI app entry point
│   ├── alembic/             # Database migrations
│   ├── scripts/
│   │   ├── seed.py          # Populates DB with dummy data
│   │   └── tick.py          # Continuous GPS simulator
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/             # Axios client + typed endpoint wrappers
│   │   ├── components/      # Reusable UI (Layout, Sidebar, TopBar, Shadcn components)
│   │   ├── pages/           # Page components per module (avls/, scheduling/, incidents/, notices/, driver/)
│   │   ├── stores/          # Zustand auth store
│   │   └── types/           # TypeScript interfaces
│   ├── Dockerfile
│   └── package.json
├── .github/workflows/ci.yml # GitHub Actions CI/CD pipeline
├── docker-compose.yml
├── architecture_decisions.md
└── README.md
```

---

## Data Simulation & Honesty Note

As stated in the project guidelines, this system works with **seeded dummy data**, not real GPS hardware.

- **Vehicles, drivers, depots, routes**: All generated by `seed.py` on first run. 5 depots across Delhi, Ghaziabad, Meerut, Noida, and Gurugram. 50 vehicles, 80 users, 12 routes with 40 real bus stops.
- **GPS telemetry**: The `tick.py` script runs in the background and inserts a new GPS ping for each active vehicle every 5-7 seconds, interpolating positions along their assigned routes. This is what makes the dots move on the live map. In production, this would be replaced by an actual TCP/MQTT ingestion service receiving data from onboard telematics hardware.
- **Duty history**: 7 days of pre-seeded rosters. Past days are marked as `COMPLETED`, today is `SCHEDULED`.
- **Incidents**: 6 sample incidents seeded across different types and severities.
- **Notices**: 5 sample CMS notices pre-loaded for demo purposes.

### Known Limitations
- No offline-first PWA caching (the driver portal requires an active internet connection).
- The executive role does not have a PDF report download feature.
- GPS simulation does not account for real-world traffic or road network constraints.
- No WebSocket implementation — we use short-polling (3-7s intervals) for live updates, which is practical but not ideal at scale.

---

## CI/CD (GitHub Actions)

A continuous integration pipeline runs on every push and pull request to `main`:

1. **Backend job**: Sets up Python 3.12, installs dependencies from `requirements.txt`, validates that the FastAPI app boots correctly, and runs any available pytest tests.
2. **Frontend job**: Sets up Node.js 20, installs npm packages, and runs a full production build (`npm run build`) to catch TypeScript and import errors before they reach production.
3. **Docker Compose job**: Builds both Docker images end-to-end to ensure the containers can be assembled without errors.

The workflow file lives at `.github/workflows/ci.yml`.

---

## Assumptions

1. GPS hardware integration is out of scope. Telemetry is simulated.
2. Depot Managers only see data from their assigned depot. Admins and Control Room have cross-depot visibility.
3. All times stored as UTC in the database, displayed in IST (`en-IN`) on the client.
4. Fleet size assumed at ~50-100 vehicles, so no time-series database or sharding needed.
5. Drivers have intermittent mobile connectivity. Standard HTTP polling was chosen over WebSockets for better resilience on spotty 4G networks.
