from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.common import HealthResponse, ReadinessResponse
from app.core.config import get_settings, Settings
from app.ai.model_registry import model_registry
from datetime import datetime

router = APIRouter()

@router.get("/health", response_model=HealthResponse)
def health(settings: Settings = Depends(get_settings)):
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        version=settings.app_version,
        timestamp=datetime.utcnow().isoformat() + "Z"
    )

@router.get("/ready", response_model=ReadinessResponse)
def ready():
    # Simplistic DB check - assume ok if we got this far in demo
    db_ok = True
    models_ok = model_registry.is_ready
    
    is_ready = db_ok and models_ok
    
    if not is_ready:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=ReadinessResponse(
                status="not_ready",
                model_artifacts_ok=models_ok,
                db_ok=db_ok,
                details={"models": model_registry.model_versions}
            ).model_dump()
        )
        
    return ReadinessResponse(
        status="ready",
        model_artifacts_ok=models_ok,
        db_ok=db_ok,
        details={"models": model_registry.model_versions}
    )
