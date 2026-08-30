from sqlalchemy.orm import Session
from app.models.hospital import Hospital
from app.repositories.base_repository import BaseRepository

class HospitalRepository(BaseRepository[Hospital]):
    def __init__(self):
        super().__init__(Hospital)

    def list_active(self, db: Session) -> list[Hospital]:
        return db.query(Hospital).filter(Hospital.is_active == True).all()

    def get_by_code(self, db: Session, code: str) -> Hospital | None:
        return db.query(Hospital).filter(Hospital.hospital_code == code).first()

    def get_nearest(self, db: Session, lat: float, lon: float, limit: int = 1) -> list[Hospital]:
        # Simplistic order_by for demo, not actual distance query without PostGIS
        return db.query(Hospital).filter(Hospital.is_active == True).limit(limit).all()

hospital_repository = HospitalRepository()
