from sqlalchemy.orm import Session
from app.models.ambulance import Ambulance
from app.repositories.base_repository import BaseRepository

class AmbulanceRepository(BaseRepository[Ambulance]):
    def __init__(self):
        super().__init__(Ambulance)

    def list_available(self, db: Session) -> list[Ambulance]:
        return db.query(Ambulance).filter(Ambulance.is_available == True).all()

    def get_by_code(self, db: Session, code: str) -> Ambulance | None:
        return db.query(Ambulance).filter(Ambulance.ambulance_code == code).first()

    def update_status(self, db: Session, id: str, status: str, is_available: bool) -> Ambulance | None:
        amb = self.get_by_id(db, id)
        if amb:
            return self.update(db, amb, {"status": status, "is_available": is_available})
        return None

    def list_all(self, db: Session) -> list[Ambulance]:
        return self.list(db)
        
    def count_by_status(self, db: Session) -> dict:
        counts = db.query(Ambulance.status, db.func.count(Ambulance.id)).group_by(Ambulance.status).all()
        return {status: count for status, count in counts}

ambulance_repository = AmbulanceRepository()
