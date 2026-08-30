from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class EmergencyType(str, Enum):
    CARDIAC = "CARDIAC"
    TRAUMA = "TRAUMA"
    RESPIRATORY = "RESPIRATORY"
    NEUROLOGICAL = "NEUROLOGICAL"
    OBSTETRIC = "OBSTETRIC"
    PEDIATRIC = "PEDIATRIC"
    BURNS = "BURNS"
    PSYCHIATRIC = "PSYCHIATRIC"
    OTHER = "OTHER"

class Severity(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"

class ConsciousnessStatus(str, Enum):
    CONSCIOUS = "CONSCIOUS"
    UNCONSCIOUS = "UNCONSCIOUS"
    SEMI_CONSCIOUS = "SEMI_CONSCIOUS"
    UNKNOWN = "UNKNOWN"

class EmergencyIntakeRequest(BaseModel):
    emergency_type: EmergencyType
    severity: Severity
    symptoms: list[str] = Field(default_factory=list)
    patient_age: int | None = Field(default=None, ge=0, le=120)
    consciousness_status: ConsciousnessStatus
    is_bleeding: bool = False
    is_accident: bool = False
    breathing_difficulty: bool = False
    chest_pain: bool = False
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    timestamp: datetime | None = None
    external_id: str | None = None

class PriorityResult(BaseModel):
    priority_class: str
    priority_score: float
    confidence_note: str = "uncalibrated estimate"
    evidence_features: dict
    model_version: str
    fallback_used: bool

class EmergencyAnalysisResponse(BaseModel):
    emergency_id: str
    external_id: str | None
    priority: PriorityResult
    normalized_features: dict
    timestamp: datetime
