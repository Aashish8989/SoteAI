from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.db.base import Base

class DispatchDecision(Base):
    __tablename__ = "dispatch_decisions"

    id = Column(String, primary_key=True)
    recommendation_id = Column(String, ForeignKey("dispatch_recommendations.id"), index=True, nullable=False)
    dispatcher_id = Column(String, nullable=True)
    action = Column(String, nullable=False) # APPROVED or OVERRIDDEN
    final_ambulance_id = Column(String, nullable=False)
    ai_recommendation_accepted = Column(Boolean, nullable=False)
    override_reason = Column(String, nullable=True)
    action_timestamp = Column(DateTime, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
