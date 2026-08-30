from app.routing.base import RoutingProvider
from app.ai.eta.inference import ETAInferenceEngine
from app.schemas.eta import ETAPredictRequest
from app.core.logging_config import get_logger

logger = get_logger(__name__)

class ETAService:
    def __init__(self):
        self.eta_engine = ETAInferenceEngine()

    async def predict_eta_for_candidate(self, ambulance: dict, emergency_lat: float, emergency_lon: float, context: dict, routing_provider: RoutingProvider) -> dict:
        try:
            route = await routing_provider.get_route(
                ambulance['latitude'], ambulance['longitude'], 
                emergency_lat, emergency_lon, 
                traffic_level=context.get('traffic_level')
            )
            
            req = ETAPredictRequest(
                origin_lat=ambulance['latitude'], origin_lon=ambulance['longitude'],
                dest_lat=emergency_lat, dest_lon=emergency_lon,
                traffic_level=context.get('traffic_level'),
                ambulance_speed_kmh=ambulance.get('max_speed_kmh', 80.0)
            )
            
            res = self.eta_engine.predict(req)
            
            return {
                "eta_minutes": res.eta_minutes,
                "distance_km": res.distance_km,
                "fallback_used": res.fallback_used
            }
        except Exception as e:
            logger.error(f"ETA prediction failed for {ambulance.get('ambulance_id', ambulance.get('id', 'unknown'))}: {str(e)}")
            return {
                "eta_minutes": None,
                "distance_km": 0.0,
                "fallback_used": True
            }

    async def predict_eta_batch(self, candidates: list[dict], emergency_lat: float, emergency_lon: float, context: dict, routing_provider: RoutingProvider) -> list[dict]:
        results = []
        for cand in candidates:
            res = await self.predict_eta_for_candidate(cand, emergency_lat, emergency_lon, context, routing_provider)
            cand.update(res)
            results.append(cand)
        return results

eta_service = ETAService()
