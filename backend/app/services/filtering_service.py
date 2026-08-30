from app.schemas.dispatch import RejectedCandidate
from app.schemas.ambulance import AmbulanceRecord
from app.core.logging_config import get_logger

logger = get_logger(__name__)

class FilterResult:
    def __init__(self):
        self.feasible: list[dict] = []
        self.rejected: list[RejectedCandidate] = []

class CandidateFilteringService:
    def filter_candidates(self, ambulances: list[AmbulanceRecord], required_capabilities: list[str] | None, emergency_lat: float, emergency_lon: float) -> FilterResult:
        result = FilterResult()
        
        sorted_ambs = sorted(ambulances, key=lambda x: x.id)
        
        for amb in sorted_ambs:
            reasons = []
            
            if not amb.is_available:
                reasons.append("Not available")
                
            if amb.status != "AVAILABLE":
                reasons.append(f"Status: {amb.status} — not eligible for dispatch")
                
            if required_capabilities:
                missing = [c for c in required_capabilities if c not in amb.capabilities]
                if missing:
                    reasons.append(f"Missing required capabilities: {missing}")
                    
            if (amb.latitude is None or amb.longitude is None) or (amb.latitude == 0.0 and amb.longitude == 0.0):
                reasons.append("Invalid location data")
                
            if amb.current_assignment_id:
                reasons.append(f"Currently assigned to emergency {amb.current_assignment_id}")
                
            if reasons:
                result.rejected.append(RejectedCandidate(ambulance_id=amb.id, rejection_reasons=reasons))
            else:
                d = amb.model_dump()
                d["ambulance_id"] = d.get("id", amb.id)  # ranking engine expects ambulance_id key
                result.feasible.append(d)
                
        logger.info(f"Filtered {len(ambulances)} candidates: {len(result.feasible)} feasible, {len(result.rejected)} rejected")
        return result

filtering_service = CandidateFilteringService()
