from pydantic import BaseModel, Field
from enum import Enum

class TrafficLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"

class WeatherCond(str, Enum):
    CLEAR = "CLEAR"
    RAIN = "RAIN"
    FOG = "FOG"
    SNOW = "SNOW"

class RoadCondition(str, Enum):
    GOOD = "GOOD"
    WET = "WET"
    ICY = "ICY"

class ETAPredictRequest(BaseModel):
    origin_lat: float = Field(ge=-90, le=90)
    origin_lon: float = Field(ge=-180, le=180)
    dest_lat: float = Field(ge=-90, le=90)
    dest_lon: float = Field(ge=-180, le=180)
    traffic_level: TrafficLevel | None = None
    time_of_day_hour: int | None = Field(default=None, ge=0, le=23)
    day_of_week: int | None = Field(default=None, ge=0, le=6)
    weather: WeatherCond | None = None
    road_condition: RoadCondition | None = None
    ambulance_speed_kmh: float | None = Field(default=None, gt=0)

class ETAPredictResponse(BaseModel):
    eta_minutes: float
    distance_km: float
    model_version: str
    fallback_used: bool
    confidence_note: str
