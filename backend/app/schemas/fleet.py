from pydantic import BaseModel, Field
from app.schemas.ambulance import AmbulanceRecord

class FleetRepositionRequest(BaseModel):
    emergency_zone_lat: float = Field(ge=-90, le=90)
    emergency_zone_lon: float = Field(ge=-180, le=180)
    current_ambulances: list[AmbulanceRecord]

class RepositioningRecommendation(BaseModel):
    ambulance_id: str
    recommended_lat: float
    recommended_lon: float
    rationale: str
    is_idle_confirmed: bool

class FleetRepositionResponse(BaseModel):
    recommendations: list[RepositioningRecommendation]
    policy_note: str = "Repositioning requires explicit operational policy approval. No automatic dispatch."
    request_id: str
