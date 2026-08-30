from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime

from app.schemas.emergency import EmergencyIntakeRequest, EmergencyAnalysisResponse
from app.services.emergency_service import emergency_service
from app.ai.priority.inference import PriorityInferenceEngine
from app.db.base import get_db
from app.core.security import get_api_key
from app.ai.exceptions import PriorityModelUnavailableError

router = APIRouter(dependencies=[Depends(get_api_key)])
priority_engine = PriorityInferenceEngine()

@router.post("/analyze", response_model=EmergencyAnalysisResponse)
def analyze_emergency(request: EmergencyIntakeRequest, db: Session = Depends(get_db)):
    data = emergency_service.process_intake(request, db)
    
    try:
        priority_res = priority_engine.predict(data["features"])
    except PriorityModelUnavailableError:
        priority_res = {
            "priority_class": request.severity,
            "priority_score": 0.5,
            "confidence_note": "Rule-based fallback",
            "evidence_features": {},
            "model_version": "fallback-rule-v1",
            "fallback_used": True
        }
        
    return EmergencyAnalysisResponse(
        emergency_id=data["emergency_id"],
        external_id=data["external_id"],
        priority=priority_res,
        normalized_features=data["features"],
        timestamp=datetime.utcnow()
    )
