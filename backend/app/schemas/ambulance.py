from pydantic import BaseModel
from datetime import datetime

class AmbulanceRecord(BaseModel):
    id: str
    ambulance_code: str
    latitude: float
    longitude: float
    is_available: bool
    status: str
    capabilities: list[str]
    equipment: dict
    current_assignment_id: str | None
    vehicle_type: str | None
    max_speed_kmh: float | None
    fuel_level: float | None
    last_telemetry_at: datetime | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class AmbulanceListResponse(BaseModel):
    items: list[AmbulanceRecord]
    total: int
    available_count: int

class AmbulanceStatusUpdate(BaseModel):
    ambulance_id: str
    new_status: str
    reason: str | None = None
