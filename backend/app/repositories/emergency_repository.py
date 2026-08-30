from sqlalchemy.orm import Session
from app.models.emergency import Emergency
from app.repositories.base_repository import BaseRepository

class EmergencyRepository(BaseRepository[Emergency]):
    def __init__(self):
        super().__init__(Emergency)

    def get_by_external_id(self, db: Session, external_id: str) -> Emergency | None:
        return db.query(Emergency).filter(Emergency.external_id == external_id).first()

    def create_emergency(self, db: Session, emergency_data: dict) -> Emergency:
        return self.create(db, emergency_data)

    def list_recent(self, db: Session, limit: int = 50) -> list[Emergency]:
        return db.query(Emergency).order_by(Emergency.created_at.desc()).limit(limit).all()

emergency_repository = EmergencyRepository()
