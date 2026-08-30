from sqlalchemy import Column, String, Float, Integer, DateTime
from sqlalchemy.sql import func
from app.db.base import Base

class DemandRecord(Base):
    __tablename__ = "demand_records"

    id = Column(String, primary_key=True)
    zone_id = Column(String, index=True, nullable=False)
    zone_lat = Column(Float, nullable=False)
    zone_lon = Column(Float, nullable=False)
    time_period_start = Column(DateTime, index=True, nullable=False)
    time_period_end = Column(DateTime, nullable=False)
    incident_count = Column(Integer, nullable=False, default=0)
    predicted_demand = Column(Float, nullable=True)
    hotspot_score = Column(Float, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
