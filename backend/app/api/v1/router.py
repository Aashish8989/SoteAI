from fastapi import APIRouter

from app.api.v1.health import router as health_router
from app.api.v1.emergency import router as emergency_router
from app.api.v1.ambulances import router as ambulances_router
from app.api.v1.dispatch import router as dispatch_router
from app.api.v1.eta import router as eta_router
from app.api.v1.explain import router as explain_router
from app.api.v1.demand import router as demand_router
from app.api.v1.fleet import router as fleet_router
from app.api.v1.incident import router as incident_router

api_router = APIRouter()
api_router.include_router(health_router, tags=["health"])
api_router.include_router(emergency_router, prefix="/emergency", tags=["emergency"])
api_router.include_router(ambulances_router, prefix="/ambulances", tags=["ambulances"])
api_router.include_router(dispatch_router, prefix="/dispatch", tags=["dispatch"])
api_router.include_router(eta_router, prefix="/eta", tags=["eta"])
api_router.include_router(explain_router, prefix="/explain", tags=["explain"])
api_router.include_router(demand_router, prefix="/demand", tags=["demand"])
api_router.include_router(fleet_router, prefix="/fleet", tags=["fleet"])
api_router.include_router(incident_router, prefix="/incident", tags=["incident"])
