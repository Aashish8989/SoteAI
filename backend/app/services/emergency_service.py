import ulid
from sqlalchemy.orm import Session
from app.schemas.emergency import EmergencyIntakeRequest
from app.repositories.emergency_repository import emergency_repository
from app.models.emergency import Emergency

class EmergencyService:
    def process_intake(self, request: EmergencyIntakeRequest, db: Session) -> dict:
        emergency_id = str(ulid.new())
        
        data = request.model_dump()
        data['id'] = emergency_id
        
        emergency = emergency_repository.create_emergency(db, data)
        
        return {
            "emergency_id": emergency.id,
            "external_id": emergency.external_id,
            "features": self.extract_priority_features(request)
        }

    def normalize_emergency_type(self, raw: str) -> str:
        return raw.upper()

    def normalize_severity(self, raw: str) -> str:
        return raw.upper()

    def extract_priority_features(self, request: EmergencyIntakeRequest) -> dict:
        return {
            "emergency_type": request.emergency_type,
            "severity": request.severity,
            "patient_age": request.patient_age,
            "consciousness_status": request.consciousness_status,
            "is_bleeding": request.is_bleeding,
            "is_accident": request.is_accident,
            "breathing_difficulty": request.breathing_difficulty,
            "chest_pain": request.chest_pain
        }

emergency_service = EmergencyService()
