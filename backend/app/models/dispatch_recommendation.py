from sqlalchemy import Column, String, Float, Boolean, DateTime, JSON, ForeignKey
from sqlalchemy.sql import func
from app.db.base import Base

class DispatchRecommendation(Base):
    __tablename__ = "dispatch_recommendations"

    id = Column(String, primary_key=True)
    request_id = Column(String, index=True, nullable=False)
    emergency_id = Column(String, ForeignKey("emergencies.id"), index=True, nullable=False)
    selected_ambulance_id = Column(String, nullable=False)
    priority_class = Column(String, nullable=False)
    priority_score = Column(Float, nullable=False)
    eta_minutes = Column(Float, nullable=True)
    ranking_score = Column(Float, nullable=False)
    fallback_used = Column(Boolean, nullable=False, default=False)
    fallback_reason = Column(String, nullable=True)
    model_versions = Column(JSON, nullable=False)
    ranking_factors = Column(JSON, nullable=False)
    alternatives_json = Column(JSON, nullable=False)
    explanation_json = Column(JSON, nullable=False)
    api_version = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), index=True)
