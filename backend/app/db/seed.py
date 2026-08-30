from sqlalchemy.orm import Session
import ulid
import random
from app.repositories.ambulance_repository import ambulance_repository
from app.repositories.hospital_repository import hospital_repository

def seed_demo_data(db: Session):
    random.seed(42)  # reproducible demo data
    existing_ambs = ambulance_repository.list_all(db)
    if not existing_ambs:
        for i in range(1, 11):
            ambulance_repository.create(db, {
                "id": str(ulid.new()),
                "ambulance_code": f"AMB-{i:03d}",
                "latitude": 40.7128 + random.uniform(-0.1, 0.1),
                "longitude": -74.0060 + random.uniform(-0.1, 0.1),
                "is_available": True,
                "status": "AVAILABLE",
                "capabilities": random.choices(["ALS", "BLS", "NICU", "BARIATRIC", "HAZMAT"], k=random.randint(1, 3)),
                "equipment": {"note": "SYNTHETIC_DEMO_DATA"}
            })
            
    existing_hosps = hospital_repository.list_active(db)
    if not existing_hosps:
        hospitals = [
            {"code": "HOSP-001", "name": "General City Hospital", "lat": 40.7200, "lon": -74.0100, "caps": ["ALS", "BLS", "TRAUMA"]},
            {"code": "HOSP-002", "name": "Northside Pediatric", "lat": 40.7300, "lon": -73.9900, "caps": ["BLS", "PEDIATRIC", "NICU"]},
            {"code": "HOSP-003", "name": "West Medical Center", "lat": 40.7100, "lon": -74.0200, "caps": ["ALS", "BLS", "CARDIAC", "BURN"]}
        ]
        for h in hospitals:
            hospital_repository.create(db, {
                "id": str(ulid.new()),
                "hospital_code": h["code"],
                "name": h["name"],
                "latitude": h["lat"],
                "longitude": h["lon"],
                "supported_capabilities": h["caps"],
                "suitability_metadata": {"note": "SYNTHETIC_DEMO_DATA"},
                "is_active": True
            })
