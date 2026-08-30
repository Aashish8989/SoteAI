"""
Baseline Dispatch Models
"""
import math

class NearestAmbulanceBaseline:
    def __init__(self):
        pass

    @staticmethod
    def haversine(lat1, lon1, lat2, lon2):
        # Radius of earth in km
        R = 6371.0
        
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        return R * c
        
    def select(self, emergency_lat: float, emergency_lon: float, candidates: list[dict]) -> dict | None:
        """
        Select the nearest available ambulance.
        Filters: is_available=True, status=AVAILABLE
        """
        available = [c for c in candidates if c.get("is_available") and c.get("status") == "AVAILABLE"]
        if not available:
            return None
            
        best_candidate = None
        min_dist = float('inf')
        
        for c in available:
            dist = self.haversine(emergency_lat, emergency_lon, c['lat'], c['lon'])
            if dist < min_dist:
                min_dist = dist
                best_candidate = c
                
        return best_candidate
