from sqlalchemy.orm import Session
from app.repositories.hospital_repository import hospital_repository

class HospitalService:
    def get_hospital_suitability_score(self, hospital: dict, capabilities_required: list[str]) -> float:
        if not hospital:
            return 0.5
        match_count = sum(1 for c in capabilities_required if c in hospital.get('supported_capabilities', []))
        if not capabilities_required:
            return 1.0
        return match_count / len(capabilities_required)

    def find_nearest_suitable(self, lat: float, lon: float, required_caps: list[str], db: Session) -> dict | None:
        hospitals = hospital_repository.get_nearest(db, lat, lon, limit=10)
        
        best = None
        best_score = -1
        
        for h in hospitals:
            h_dict = {
                "id": h.id,
                "supported_capabilities": h.supported_capabilities,
                "note": "hospital suitability based on SYNTHETIC_DEMO_DATA — not real-time capacity"
            }
            score = self.get_hospital_suitability_score(h_dict, required_caps)
            if score > best_score:
                best = h_dict
                best_score = score
                
        return best

hospital_service = HospitalService()
