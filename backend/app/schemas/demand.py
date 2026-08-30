from pydantic import BaseModel, Field

class DemandForecastRequest(BaseModel):
    zone_lat: float = Field(ge=-90, le=90)
    zone_lon: float = Field(ge=-180, le=180)
    zone_radius_km: float = Field(default=5.0, gt=0)
    forecast_horizon_hours: int = Field(default=4, ge=1, le=24)
    time_of_day_hour: int | None = Field(default=None, ge=0, le=23)
    day_of_week: int | None = Field(default=None, ge=0, le=6)

class DemandForecastResponse(BaseModel):
    zone_lat: float
    zone_lon: float
    zone_radius_km: float
    forecast_horizon_hours: int
    predicted_demand: float
    hotspot_score: float
    confidence_note: str
    model_version: str
    data_source_note: str = "SYNTHETIC_DEMO_DATA — not calibrated to real incident data"
