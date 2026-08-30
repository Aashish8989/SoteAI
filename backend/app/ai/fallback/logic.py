import math
from app.core.logging_config import get_logger

logger = get_logger(__name__)

def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

class FallbackLogic:
    def select_nearest_available(self, candidates: list[dict], emergency_lat: float, emergency_lon: float) -> tuple[dict | None, str]:
        available = [c for c in candidates if c.get('status') == 'AVAILABLE']
        if not available:
            return None, "No available candidates"
            
        for cand in available:
            cand['distance_km'] = haversine(cand.get('latitude', 0.0), cand.get('longitude', 0.0), emergency_lat, emergency_lon)
            
        sorted_cands = sorted(available, key=lambda x: x['distance_km'])
        
        logger.info("Fallback: Selected nearest available candidate.")
        return sorted_cands[0], "Nearest available based on haversine distance"
