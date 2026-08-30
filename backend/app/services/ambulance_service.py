from sqlalchemy.orm import Session
import ulid
from app.repositories.ambulance_repository import ambulance_repository
from app.schemas.ambulance import AmbulanceRecord
import random

class AmbulanceService:
    def get_all_ambulances(self, db: Session, status_filter: str | None = None) -> list[AmbulanceRecord]:
        ambs = ambulance_repository.list_all(db)
        if status_filter:
            ambs = [a for a in ambs if a.status == status_filter]
        return [AmbulanceRecord.model_validate(a) for a in ambs]

    def get_ambulance_by_id(self, db: Session, ambulance_id: str) -> AmbulanceRecord | None:
        amb = ambulance_repository.get_by_id(db, ambulance_id)
        if amb:
            return AmbulanceRecord.model_validate(amb)
        return None

    def validate_status_transition(self, current: str, new: str) -> bool:
        valid_transitions = {
            "AVAILABLE": ["DISPATCHED", "MAINTENANCE", "OFFLINE"],
            "DISPATCHED": ["AVAILABLE", "BUSY", "MAINTENANCE", "OFFLINE"],
            "BUSY": ["AVAILABLE", "MAINTENANCE", "OFFLINE"],
            "MAINTENANCE": ["AVAILABLE", "OFFLINE"],
            "OFFLINE": ["AVAILABLE", "MAINTENANCE"]
        }
        return new in valid_transitions.get(current, [])

    def seed_demo_ambulances(self, db: Session):
        existing = ambulance_repository.list_all(db)
        if existing:
            return

        demo_data = [
            {"code": f"AMB-{i:03d}", "caps": random.choices(["ALS", "BLS", "NICU", "BARIATRIC"], k=random.randint(1, 2))}
            for i in range(1, 11)
        ]
        
        for d in demo_data:
            ambulance_repository.create(db, {
                "id": str(ulid.new()),
                "ambulance_code": d["code"],
                "latitude": 40.7128 + random.uniform(-0.1, 0.1),
                "longitude": -74.0060 + random.uniform(-0.1, 0.1),
                "is_available": True,
                "status": "AVAILABLE",
                "capabilities": d["caps"],
                "equipment": {"demo_label": "SYNTHETIC_DEMO_DATA"}
            })

ambulance_service = AmbulanceService()
