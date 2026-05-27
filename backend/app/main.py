"""
NCRTC Bus Management System — FastAPI Application Entry Point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router

app = FastAPI(
    title="NCRTC Bus Management System",
    description=(
        "Backend API for the feeder bus network management system "
        "around the Delhi-NCR rapid-rail corridor. Provides AVLS, "
        "Scheduling, Incident Management, and CMS modules."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS — allow the Vite dev server and any origin in dev ─────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── API v1 Router ──────────────────────────────────────────────
app.include_router(api_router, prefix="/api/v1")


# ── Health Check ────────────────────────────────────────────────
@app.get("/health", tags=["infra"])
async def health_check():
    """Liveness probe for Docker / load-balancer."""
    return {"status": "healthy", "service": "ncrtc-bus-api"}
