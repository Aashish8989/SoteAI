from pydantic import BaseModel, Field
from datetime import datetime
from app.schemas.emergency import EmergencyIntakeRequest, PriorityResult

class DispatchRecommendRequest(BaseModel):
    emergency: EmergencyIntakeRequest
    ambulance_pool: list[str] | None = None

class RankedAmbulance(BaseModel):
    ambulance_id: str
    rank: int
    ranking_score: float
    eta_minutes: float | None
    distance_km: float
    capabilities: list[str]
    status: str
    selection_reasons: list[str]
    selection_reasons_human: str

class RejectedCandidate(BaseModel):
    ambulance_id: str
    rejection_reasons: list[str]

class ExplanationFactor(BaseModel):
    factor_name: str
    value: float | str
    weight: float
    contribution: float
    human_description: str

class Explanation(BaseModel):
    summary: str
    factors: list[ExplanationFactor]
    machine_readable: dict

class DispatchRecommendResponse(BaseModel):
    ai_name: str = "SOTE AI"
    api_version: str = "v1"
    request_id: str
    timestamp: datetime
    fallback_used: bool
    fallback_reason: str | None
    emergency_id: str
    priority: PriorityResult
    selected_ambulance: RankedAmbulance
    alternatives: list[RankedAmbulance]
    rejected_candidates: list[RejectedCandidate]
    explanation: Explanation
    model_versions: dict
    routing_status: str = "mock"
    data_source_status: str = "synthetic_demo"
    dispatcher_action_required: bool = True

class DispatchApproveRequest(BaseModel):
    recommendation_id: str
    dispatcher_id: str | None = None

class DispatchOverrideRequest(BaseModel):
    recommendation_id: str
    override_ambulance_id: str
    override_reason: str = Field(min_length=10)
    dispatcher_id: str | None = None

class DispatchDecisionResponse(BaseModel):
    decision_id: str
    recommendation_id: str
    action: str
    final_ambulance_id: str
    ai_recommendation_accepted: bool
    override_reason: str | None
    action_timestamp: datetime
    audit_logged: bool = True
