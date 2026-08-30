import math
from app.routing.base import RoutingProvider, RouteResult
from app.core.logging_config import get_logger

logger = get_logger(__name__)

def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

class MockRoutingProvider(RoutingProvider):
    async def get_route(self, origin_lat: float, origin_lon: float, dest_lat: float, dest_lon: float, **kwargs) -> RouteResult:
        logger.debug("Using mock routing provider")
        distance = haversine(origin_lat, origin_lon, dest_lat, dest_lon)
        
        speed = 60.0
        traffic = kwargs.get('traffic_level')
        
        if traffic == 'LOW':
            speed *= 1.0
        elif traffic == 'MEDIUM':
            speed *= (1 / 1.3)
        elif traffic == 'HIGH':
            speed *= (1 / 1.7)
            
        duration = (distance / speed) * 60.0 if speed > 0 else 60.0
        
        return RouteResult(
            distance_km=distance,
            duration_minutes=duration,
            provider="mock_haversine",
            fallback_used=False
        )
