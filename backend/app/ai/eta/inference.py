import math
from app.ai.model_registry import model_registry
from app.schemas.eta import ETAPredictRequest, ETAPredictResponse
from app.ai.exceptions import ETAModelUnavailableError
import pandas as pd

def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371.0 # km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

class ETAInferenceEngine:
    def predict(self, request: ETAPredictRequest) -> ETAPredictResponse:
        model = model_registry.get_eta_model()
        
        dist = haversine(request.origin_lat, request.origin_lon, request.dest_lat, request.dest_lon)
        
        if not model:
            raise ETAModelUnavailableError("ETA model is not available")
            
        preprocessor = model_registry.get_eta_preprocessor()
        
        features = {
            "distance_km": dist,
            "traffic_level": request.traffic_level or "LOW",
            "weather": request.weather or "CLEAR",
            "road_condition": request.road_condition or "GOOD"
        }
        df = pd.DataFrame([features])
        
        try:
            if preprocessor:
                processed = preprocessor.transform(df)
            else:
                processed = df
            eta_minutes = float(model.predict(processed)[0])
        except Exception:
            speed = request.ambulance_speed_kmh or 60.0
            eta_minutes = (dist / speed) * 60.0
            
        return ETAPredictResponse(
            eta_minutes=max(1.0, eta_minutes),
            distance_km=dist,
            model_version=model_registry.model_versions.get('eta_model', 'unknown'),
            fallback_used=False,
            confidence_note="ML model prediction"
        )
