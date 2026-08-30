from pydantic import BaseModel, Field
from datetime import datetime

class IncidentVideoRequest(BaseModel):
    video_url: str = Field(..., description="Cloudinary or public URL of the recorded incident video")
    latitude: float | None = Field(None, ge=-90, le=90, description="Latitude where incident occurred")
    longitude: float | None = Field(None, ge=-180, le=180, description="Longitude where incident occurred")
    timestamp: datetime | None = Field(None, description="Timestamp of the incident")

class RiskAssessment(BaseModel):
    is_risk: bool = Field(..., description="Whether a significant threat or hazard is detected")
    risk_level: str = Field(..., description="Risk severity level: LOW, MEDIUM, HIGH, CRITICAL")
    hazard_type: str = Field(..., description="Type of threat identified (e.g., VEHICLE_COLLISION, FIRE, CORDIAC_EMERGENCY)")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Heuristic AI confidence level")

class AuthenticityAssessment(BaseModel):
    is_real: bool = Field(..., description="True if verified as a real accident; False if staged or fraudulent")
    authenticity_score: float = Field(..., ge=0.0, le=1.0, description="Authenticity confidence score")
    staged_indicators: list[str] = Field(..., description="List of markers indicating potential staging or fraud")
    analysis_notes: str = Field(..., description="Detailed explanation of real vs fake assessment")

class FIRReport(BaseModel):
    fir_number: str = Field(..., description="Unique generated First Information Report identifier")
    date_of_report: datetime = Field(..., description="Date and time the report was filed")
    place_of_occurrence: str = Field(..., description="Formatted location details")
    details_of_offence: str = Field(..., description="Summary of the incident offence/type")
    description_of_scene: str = Field(..., description="Detailed description of the recorded scene")
    recommended_action: str = Field(..., description="Action items for emergency dispatchers or police units")

class IncidentAnalysisResponse(BaseModel):
    request_id: str = Field(..., description="Unique transaction identifier")
    timestamp: datetime = Field(..., description="Analysis completion timestamp")
    video_url: str = Field(..., description="Analyzed video URL source")
    risk_assessment: RiskAssessment
    authenticity_assessment: AuthenticityAssessment
    fir_report: FIRReport
    data_source_status: str = "SYNTHETIC_DEMO_DATA"
