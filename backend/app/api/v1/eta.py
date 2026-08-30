from fastapi import APIRouter, Depends
from app.schemas.eta import ETAPredictRequest, ETAPredictResponse
from app.core.security import get_api_key
from app.ai.eta.inference import ETAInferenceEngine
from app.ai.exceptions import ETAModelUnavailableError
import math

router = APIRouter(dependencies=[Depends(get_api_key)])
eta_engine = ETAInferenceEngine()

@router.post("/predict", response_model=ETAPredictResponse)
def predict_eta(request: ETAPredictRequest):
    try:
        return eta_engine.predict(request)
    except ETAModelUnavailableError:
        # Fallback haversine
        R = 6371.0
        dlat = math.radians(request.dest_lat - request.origin_lat)
        dlon = math.radians(request.dest_lon - request.origin_lon)
        a = math.sin(dlat/2)**2 + math.cos(math.radians(request.origin_lat)) * math.cos(math.radians(request.dest_lat)) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        dist = R * c
        speed = request.ambulance_speed_kmh or 60.0
        
        return ETAPredictResponse(
            eta_minutes=(dist/speed)*60,
            distance_km=dist,
            model_version="haversine-fallback",
            fallback_used=True,
            confidence_note="Model unavailable"
        )
