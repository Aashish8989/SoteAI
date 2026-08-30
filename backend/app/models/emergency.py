from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, JSON
from sqlalchemy.sql import func
from app.db.base import Base

class Emergency(Base):
    __tablename__ = "emergencies"

    id = Column(String, primary_key=True)
    external_id = Column(String, index=True, nullable=True)
    emergency_type = Column(String, nullable=False)
    severity = Column(String, nullable=False)
    symptoms = Column(JSON, nullable=False, default=list)
    patient_age = Column(Integer, nullable=True)
    consciousness_status = Column(String, nullable=False)
    is_bleeding = Column(Boolean, nullable=False, default=False)
    is_accident = Column(Boolean, nullable=False, default=False)
    breathing_difficulty = Column(Boolean, nullable=False, default=False)
    chest_pain = Column(Boolean, nullable=False, default=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    timestamp = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
