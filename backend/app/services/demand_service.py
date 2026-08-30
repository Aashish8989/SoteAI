from app.schemas.demand import DemandForecastRequest, DemandForecastResponse
import random

class DemandService:
    def forecast(self, request: DemandForecastRequest) -> DemandForecastResponse:
        # V1: Simple heuristic based forecast clearly labeled as synthetic
        base = 0.5
        if request.time_of_day_hour is not None:
            if 8 <= request.time_of_day_hour <= 18:
                base = 0.8
        
        noise = random.uniform(-0.1, 0.1)
        score = max(0.0, min(1.0, base + noise))
        demand = score * 10 * request.zone_radius_km
        
        return DemandForecastResponse(
            zone_lat=request.zone_lat,
            zone_lon=request.zone_lon,
            zone_radius_km=request.zone_radius_km,
            forecast_horizon_hours=request.forecast_horizon_hours,
            predicted_demand=demand,
            hotspot_score=score,
            confidence_note="SYNTHETIC_DEMO_DATA — heuristic-based prediction",
            model_version="heuristic-v1.0.0"
        )

demand_service = DemandService()
