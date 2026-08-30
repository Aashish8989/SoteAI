from fastapi import APIRouter, Depends
import ulid
from app.schemas.fleet import FleetRepositionRequest, FleetRepositionResponse, RepositioningRecommendation
from app.core.security import get_api_key

router = APIRouter(dependencies=[Depends(get_api_key)])

@router.post("/reposition", response_model=FleetRepositionResponse)
def reposition_fleet(request: FleetRepositionRequest):
    recs = []
    
    # Dummy repositioning logic for prototype
    idle = [a for a in request.current_ambulances if a.status == "AVAILABLE"]
    if idle:
        recs.append(RepositioningRecommendation(
            ambulance_id=idle[0].id,
            recommended_lat=request.emergency_zone_lat + 0.05,
            recommended_lon=request.emergency_zone_lon + 0.05,
            rationale="Pre-positioning closer to predicted high-demand zone.",
            is_idle_confirmed=True
        ))
        
    return FleetRepositionResponse(
        recommendations=recs,
        request_id=str(ulid.new())
    )
