from sqlalchemy import Column, String, Float, Boolean, DateTime, JSON
from sqlalchemy.sql import func
from app.db.base import Base

class Hospital(Base):
    __tablename__ = "hospitals"

    id = Column(String, primary_key=True)
    hospital_code = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    supported_capabilities = Column(JSON, nullable=False, default=list)
    suitability_metadata = Column(JSON, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
