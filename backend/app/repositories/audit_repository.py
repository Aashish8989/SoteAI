from sqlalchemy.orm import Session
from app.models.audit_log import AuditLog
from app.repositories.base_repository import BaseRepository

class AuditRepository(BaseRepository[AuditLog]):
    def __init__(self):
        super().__init__(AuditLog)

    def create_audit_log(self, db: Session, data: dict) -> AuditLog:
        return self.create(db, data)

    def list_by_event_type(self, db: Session, event_type: str, limit: int = 100) -> list[AuditLog]:
        return db.query(AuditLog).filter(AuditLog.event_type == event_type).order_by(AuditLog.event_timestamp.desc()).limit(limit).all()

    def list_by_request_id(self, db: Session, request_id: str) -> list[AuditLog]:
        return db.query(AuditLog).filter(AuditLog.request_id == request_id).all()

audit_repository = AuditRepository()
