from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.schemas.dispatch import (
    DispatchRecommendRequest, DispatchRecommendResponse,
    DispatchApproveRequest, DispatchDecisionResponse,
    DispatchOverrideRequest
)
from app.services.dispatch_service import dispatch_service
from app.db.base import get_db
from app.core.security import get_api_key
from app.core.config import get_settings, Settings
from app.routing.factory import get_routing_provider
from app.ai.exceptions import NoFeasibleCandidatesError

router = APIRouter(dependencies=[Depends(get_api_key)])

@router.post("/recommend", response_model=DispatchRecommendResponse)
async def recommend(request: DispatchRecommendRequest, db: Session = Depends(get_db), settings: Settings = Depends(get_settings)):
    try:
        routing_provider = get_routing_provider()
        return await dispatch_service.recommend(request, db, settings, routing_provider)
    except NoFeasibleCandidatesError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/approve", response_model=DispatchDecisionResponse)
async def approve(request: DispatchApproveRequest, db: Session = Depends(get_db), settings: Settings = Depends(get_settings)):
    try:
        return await dispatch_service.approve(request, db, settings)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
        
@router.post("/override", response_model=DispatchDecisionResponse)
async def override(request: DispatchOverrideRequest, db: Session = Depends(get_db), settings: Settings = Depends(get_settings)):
    try:
        return await dispatch_service.override(request, db, settings)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
