from sqlalchemy import Column, String, Float, Boolean, DateTime, JSON
from sqlalchemy.sql import func
from app.db.base import Base

class Ambulance(Base):
    __tablename__ = "ambulances"

    id = Column(String, primary_key=True)
    ambulance_code = Column(String, unique=True, index=True, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    is_available = Column(Boolean, default=True, index=True)
    status = Column(String, default="AVAILABLE", index=True)
    capabilities = Column(JSON, nullable=False, default=list)
    equipment = Column(JSON, nullable=False, default=dict)
    current_assignment_id = Column(String, nullable=True)
    vehicle_type = Column(String, nullable=True)
    max_speed_kmh = Column(Float, nullable=True, default=80.0)
    fuel_level = Column(Float, nullable=True)
    last_telemetry_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
