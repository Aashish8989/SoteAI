from sqlalchemy.orm import Session
import ulid
from datetime import datetime
from app.models.audit_log import AuditLog
from app.repositories.audit_repository import audit_repository
from app.core.logging_config import get_logger

logger = get_logger(__name__)

class AuditService:
    def _create_log(self, db: Session, event_type: str, request_id: str, data: dict) -> AuditLog:
        log_data = {
            "id": str(ulid.new()),
            "event_type": event_type,
            "request_id": request_id,
            "event_timestamp": datetime.utcnow(),
            "api_version": "v1",
            **data
        }
        log = audit_repository.create_audit_log(db, log_data)
        logger.info(f"Audit log: {event_type}", extra={"extra_fields": log_data})
        return log

    def log_recommendation(self, db: Session, request_id: str, recommendation_id: str, emergency_id: str, selected_ambulance_id: str, priority_class: str, fallback_used: bool, model_versions: dict, ranking_factors: dict, api_version: str) -> AuditLog:
        return self._create_log(db, "RECOMMENDATION", request_id, {
            "recommendation_id": recommendation_id,
            "emergency_id": emergency_id,
            "ambulance_id": selected_ambulance_id,
            "outcome_data": {"priority_class": priority_class, "fallback_used": fallback_used},
            "model_version": model_versions.get('priority_model'),
            "ranking_factors": ranking_factors,
            "api_version": api_version
        })

    def log_approval(self, db: Session, request_id: str, recommendation_id: str, dispatcher_id: str, final_ambulance_id: str) -> AuditLog:
        return self._create_log(db, "APPROVAL", request_id, {
            "recommendation_id": recommendation_id,
            "dispatcher_id": dispatcher_id,
            "ambulance_id": final_ambulance_id
        })

    def log_override(self, db: Session, request_id: str, recommendation_id: str, dispatcher_id: str, override_ambulance_id: str, override_reason: str) -> AuditLog:
        return self._create_log(db, "OVERRIDE", request_id, {
            "recommendation_id": recommendation_id,
            "dispatcher_id": dispatcher_id,
            "ambulance_id": override_ambulance_id,
            "outcome_data": {"override_reason": override_reason}
        })

    def log_fallback(self, db: Session, request_id: str, fallback_reason: str) -> AuditLog:
        return self._create_log(db, "FALLBACK", request_id, {
            "outcome_data": {"fallback_reason": fallback_reason}
        })

audit_service = AuditService()
