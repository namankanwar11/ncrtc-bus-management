# Architecture & Development Decisions

## Project: NCRTC Bus Management System

### 1. Technology Stack Selection
Based on the approved technologies listed in the project brief, we selected the following stack to optimize for speed, type safety, and maintainability:
*   **Backend**: **FastAPI** (Python). Chosen over Spring Boot for its rapid development speed, built-in asynchronous support (perfect for concurrent GPS telemetry), and automatic Swagger documentation.
*   **Database**: **PostgreSQL** accessed via **SQLAlchemy (Async)** and migrated with **Alembic**. PostgreSQL was chosen over MySQL due to its superior handling of geographic data and native JSON support.
*   **Frontend**: **React.js** (built with Vite). Chosen over Angular for its massive ecosystem and component reusability. We utilized **TailwindCSS** for responsive styling and **React Query** for robust server-state management.
*   **Deployment & Cloud**: **Docker & AWS EC2**. Ensures a "one-click" setup for evaluators, spinning up the database, backend, frontend, and telemetry simulator simultaneously. The target production environment is an AWS EC2 instance.
*   **CI/CD**: **GitHub Actions**. Automated workflows are configured to validate Python dependencies and build the React frontend upon every commit to the main branch.

---

### 2. Key Architectural Decisions

#### A. Monolithic Architecture over Microservices
Despite the system having four distinct modules (AVLS, Scheduling, IMS, CMS), we opted for a **Modular Monolith** rather than microservices. Given the team size and the capstone's scope, the operational overhead of microservices (service discovery, network latency, distributed tracing) would introduce unnecessary complexity. The modules are logically separated via FastAPI routers but share the same database instance.

#### B. Polling vs. WebSockets
For the live AVLS tracking and Driver CMS Notices, we chose **Short-Polling (3s to 7s)** instead of WebSockets. 
*   *Reasoning:* WebSockets require persistent connections which can drain mobile batteries and complicate load balancing. Since the required update frequency is 5-10 seconds, HTTP polling provides sufficient "real-time" feel while remaining stateless and infinitely easier to scale.

#### C. RBAC via Dependency Injection
Role-Based Access Control (RBAC) was implemented centrally using FastAPI's `Depends` injection. Instead of writing authorization checks inside every API controller, we created a single `@require_roles()` decorator. This ensures that a single source of truth governs security, preventing human error when adding new endpoints.

#### D. Optimistic UI Updates
For critical driver actions, like acknowledging a duty, the React frontend utilizes **Optimistic Updates**. The UI instantly assumes the API request will succeed (updating the button to "Acknowledged" immediately) and reverts only if the backend returns an error. This masks network latency and creates a snappy, app-like feel for drivers on potentially spotty 4G connections.

---

### 3. Necessary Assumptions Made

1.  **Hardware Abstraction**: We assumed that actual integration with bus CAN-bus hardware and external GPS trackers is out of scope. To compensate, telemetry is simulated via a background Python script (`tick.py`) that intelligently interpolates vehicle positions along their assigned routes and writes directly to the database.
2.  **Network Stability**: We assumed drivers will have intermittent internet access. While offline-first PWA features weren't fully implemented, the design choice to rely on standard HTTP requests allows native browser retry mechanics to function better than dropped WebSocket connections.
3.  **Depot Scoping**: We assumed a strict hierarchy where Depot Managers and Drivers only ever need to see data (vehicles, routes, rosters) belonging to their assigned depot, whereas Admins and Control Room operators have global "God-mode" visibility.
4.  **Date/Time Constraints**: All times are recorded in UTC in the database but are cast to local time (`en-IN`) on the client side to avoid timezone-related shift scheduling bugs. 
5.  **Scale**: We assumed a fleet size of roughly 100-500 vehicles. Thus, complex database sharding or a dedicated timeseries database (like TimescaleDB) for `gps_ping` data was deemed unnecessary, relying instead on standard PostgreSQL B-Tree indexes on `(vehicle_id, ts)`.

---

### 4. Cloud & CI/CD Strategy

*   **GitHub Actions (CI/CD)**: A continuous integration pipeline (`.github/workflows/ci.yml`) is integrated into the repository. It automatically provisions Ubuntu environments, installs dependencies, runs backend validation, and builds the frontend React application to ensure code quality on every push and pull request.
*   **AWS Infrastructure**: While the submission is tested locally via Docker Compose, the architectural design targets **AWS EC2 (Elastic Compute Cloud)** for hosting the Docker daemon. The application's containerized nature (Database, Backend, Frontend, Tick Script) guarantees parity between the local evaluator's machine and the AWS production server. AWS S3 could easily be integrated later for scalable notice attachments or driver photo uploads.
