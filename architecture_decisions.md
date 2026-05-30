# Architecture & Development Decisions

## Project: NCRTC Bus Management System

### 1. Technology Stack Selection

Based on the approved technologies listed in the project brief, we selected the following stack:

- **Backend**: **FastAPI** (Python 3.12). Chosen over Spring Boot for three reasons: (1) native async/await for concurrent GPS telemetry writes without thread-pool exhaustion, (2) auto-generated Swagger docs at `/docs` for zero-effort API documentation, (3) significantly faster development velocity for a solo project — no XML config, no annotation boilerplate.
- **Database**: **PostgreSQL 16 + PostGIS** via **SQLAlchemy (Async ORM)** with **Alembic** migrations. PostgreSQL was chosen over MySQL for its superior geographic data handling (PostGIS extension), native JSON/JSONB support, and robust `ENUM` type support which we use heavily for roles, statuses, and incident types.
- **Frontend**: **React 18** built with **Vite** (not CRA or Next.js). Vite was chosen because we don't need server-side rendering — this is a SPA. We use **TypeScript** for type safety, **TailwindCSS** for styling, **React Query** for server-state caching, and **Zustand** for client auth state.
- **Maps**: **Leaflet + React-Leaflet** for the AVLS live tracking map and trip history replay.
- **DevOps**: **Docker Compose** for local development and evaluation. **GitHub Actions** for CI/CD.

---

### 2. Key Architectural Decisions

#### A. Modular Monolith over Microservices
Despite having four distinct modules (AVLS, Scheduling, IMS, CMS), we chose a **Modular Monolith**. The modules are logically separated via FastAPI routers (`api/v1/avls.py`, `api/v1/scheduling.py`, etc.) but share one database and one deployment unit. For a team of one and a fleet of 50 vehicles, microservices would introduce unnecessary operational complexity (service discovery, inter-service auth, distributed transactions) with zero practical benefit.

#### B. Short-Polling over WebSockets
For live AVLS tracking and driver notice updates, we use **HTTP short-polling at 3-7 second intervals** instead of WebSockets.

Reasoning: WebSockets require persistent TCP connections which drain mobile batteries, complicate horizontal scaling (sticky sessions), and break silently on unreliable 4G networks. Since the GPS simulator ticks every 5-7 seconds, polling at 3s provides a sufficiently "live" feel while remaining completely stateless. If this were a 1000+ vehicle production system, we'd invest in WebSockets with a Redis pub/sub broker.

#### C. RBAC via Dependency Injection
Role-Based Access Control is implemented as a single reusable FastAPI dependency (`core/rbac.py`). Instead of scattering `if user.role != 'admin'` checks throughout the codebase, every endpoint declares its allowed roles:

```python
@router.post("/duties")
async def create_duty(user=Depends(require_roles(UserRole.ADMIN, UserRole.DEPOT_MANAGER))):
```

This creates a single source of truth for authorization and makes it impossible to accidentally leave an endpoint unprotected.

#### D. Depot-Level Data Sandboxing
Depot Managers and Drivers are automatically scoped to their assigned depot. The filtering happens at the query level — when a Depot Manager requests `/scheduling/duties`, the backend silently injects `WHERE vehicle.depot_id = current_user.depot_id`. Admins and Control Room operators bypass this filter.

#### E. Optimistic UI Updates
For latency-sensitive driver actions (acknowledging a duty, tapping the panic button), the React frontend uses **optimistic updates** via React Query's `onMutate`. The UI updates instantly and reverts only if the server returns an error. This masks network latency on spotty mobile connections.

---

### 3. Assumptions Made

1. **Hardware Abstraction**: Actual GPS tracker / CAN-bus integration is out of scope. Telemetry is simulated via `tick.py` which interpolates vehicle positions along route waypoints.
2. **Depot Hierarchy**: Strict scoping — Depot Managers see only their depot's data. Admins and Control Room have global visibility.
3. **Timezone Handling**: All timestamps stored as UTC in PostgreSQL. Rendered in IST (`en-IN`) on the frontend.
4. **Scale Assumptions**: ~50-100 vehicles. No need for TimescaleDB, database sharding, or message queues at this scale.
5. **Network Conditions**: Drivers assumed to have intermittent 4G. HTTP polling chosen over WebSockets for better resilience to connection drops.

---

### 4. CI/CD Strategy (GitHub Actions)

The repository includes a GitHub Actions workflow (`.github/workflows/ci.yml`) that runs on every push and PR to `main`:

1. **Backend Validation**: Spins up a real PostgreSQL 16 service container, installs Python dependencies, validates that all FastAPI modules import cleanly, and runs pytest if test files exist.
2. **Frontend Build**: Installs Node.js 20 dependencies, runs TypeScript type checking, and produces a production Vite build to catch any import or compilation errors.
3. **Docker Build**: After both jobs pass, builds both Docker images end-to-end to verify containerization integrity.

### 5. Production Deployment Path

While this submission runs locally via Docker Compose, the design targets **AWS EC2** for production:
- Pull the repo onto an EC2 instance
- Run `docker compose up --build -d`
- The containerized architecture (DB + Backend + Frontend + Tick) guarantees identical behavior between local and cloud environments
- S3 could be added later for notice attachments or driver photo uploads
