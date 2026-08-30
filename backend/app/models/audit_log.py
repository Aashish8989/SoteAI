from sqlalchemy import Column, String, DateTime, JSON
from sqlalchemy.sql import func
from app.db.base import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String, primary_key=True)
    event_type = Column(String, index=True, nullable=False)
    request_id = Column(String, index=True, nullable=False)
    recommendation_id = Column(String, index=True, nullable=True)
    emergency_id = Column(String, nullable=True)
    ambulance_id = Column(String, nullable=True)
    dispatcher_id = Column(String, nullable=True)
    model_version = Column(String, nullable=True)
    api_version = Column(String, nullable=False)
    ranking_factors = Column(JSON, nullable=True)
    outcome_data = Column(JSON, nullable=True)
    event_timestamp = Column(DateTime, index=True, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
