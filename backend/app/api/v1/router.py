from fastapi import APIRouter

from app.api.v1.endpoints import (
    ai_assistant,
    analytics,
    dashboard,
    deliveries,
    employees,
    health,
)

api_router = APIRouter()

api_router.include_router(
    health.router,
    tags=["Health"],
)

api_router.include_router(
    employees.router,
    prefix="/employees",
    tags=["Employees"],
)

api_router.include_router(
    deliveries.router,
    prefix="/deliveries",
    tags=["Deliveries"],
)

api_router.include_router(
    dashboard.router,
    prefix="/dashboard",
    tags=["Dashboard"],
)

api_router.include_router(
    analytics.router,
    prefix="/analytics",
    tags=["Analytics"],
)

api_router.include_router(
    ai_assistant.router,
    prefix="/assistant",
    tags=["AI Assistant"],
)