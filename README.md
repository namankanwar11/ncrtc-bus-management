# NCRTC Bus Management System

This is the capstone project for the NCR Transport Corporation (NCRTC) feeder bus network. It is a full-stack fleet management system designed to track live bus locations, schedule driver duties, manage on-road incidents, and publish notices to drivers.

## Modules Built

1. **AVLS (Live Map & History)**: Real-time tracking of active buses using simulated GPS telemetry.
2. **Scheduling**: Roster management for assigning drivers and vehicles to daily routes.
3. **IMS (Incidents)**: Kanban-style incident tracker with a one-tap Panic Button for drivers.
4. **CMS (Notices)**: Admin notice publishing system with instant driver notifications.

## Tech Stack

*   **Backend**: Python, FastAPI, SQLAlchemy (Async)
*   **Database**: PostgreSQL
*   **Frontend**: React (Vite), Tailwind CSS, React Query
*   **Deployment**: Docker & Docker Compose

---

## Quickstart (How to Run)

To run this project locally, you only need Docker installed.

1. Clone this repository:
   ```bash
   git clone https://github.com/namankanwar11/ncrtc-bus-management.git
   cd ncrtc-bus-management
   ```

2. Start the application using Docker Compose:
   ```bash
   docker compose up --build -d
   ```
   *(This will automatically start the database, backend API, frontend web app, and the background GPS tick script. It also automatically seeds the database with dummy data so you can test it immediately).*

3. Access the portals:
   *   **Main Application**: [http://localhost:3000](http://localhost:3000)
   *   **API Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)

## Demo Credentials

The database is pre-seeded with dummy users for testing. You can use the "Quick Login (Demo)" buttons on the login page, or manually log in with these credentials:

| Role | Username | Password |
| :--- | :--- | :--- |
| **Admin** | `admin.demo` | `password123` |
| **Control Room** | `control.demo` | `password123` |
| **Depot Manager** | `manager.anand` | `password123` |
| **Driver** | `vivaan.verma1` | `password123` |

## Note on Architecture & Data Simulation

As per the project guidelines, this repository uses a monolithic architecture (FastAPI) and simulates live hardware tracking. The live GPS map is animated by a small Python script (`backend/scripts/tick.py`) that runs in the background and continuously drips GPS coordinates into the database. In a real-world scenario, this would be replaced by a TCP socket ingestion service. 

For more details on the design choices, see `architecture_decisions.md`.
