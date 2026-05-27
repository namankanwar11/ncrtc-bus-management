"""
API v1 Router — aggregates all module routers under /api/v1.
"""

from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.admin import router as admin_router
from app.api.v1.avls import router as avls_router
from app.api.v1.scheduling import router as scheduling_router
from app.api.v1.incidents import router as incidents_router
from app.api.v1.notices import router as notices_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(admin_router)
api_router.include_router(avls_router)
api_router.include_router(scheduling_router)
api_router.include_router(incidents_router)
api_router.include_router(notices_router)
