import ulid
from datetime import datetime
from sqlalchemy.orm import Session
from app.core.config import Settings
from app.routing.base import RoutingProvider
from app.schemas.dispatch import (
    DispatchRecommendRequest, DispatchRecommendResponse,
    DispatchApproveRequest, DispatchDecisionResponse,
    DispatchOverrideRequest
)
from app.schemas.emergency import EmergencyIntakeRequest, PriorityResult
from app.services.emergency_service import emergency_service
from app.services.ambulance_service import ambulance_service
from app.services.filtering_service import filtering_service
from app.services.eta_service import eta_service
from app.services.ranking_service import ranking_service
from app.services.explanation_service import explanation_service
from app.services.audit_service import audit_service
from app.repositories.dispatch_repository import dispatch_repository
from app.ai.priority.inference import PriorityInferenceEngine
from app.ai.exceptions import NoFeasibleCandidatesError, PriorityModelUnavailableError
from app.ai.fallback.logic import FallbackLogic
from app.ai.model_registry import model_registry
from app.core.logging_config import get_request_id, get_logger

logger = get_logger(__name__)

class DispatchService:
    def __init__(self):
        self.priority_engine = PriorityInferenceEngine()
        self.fallback_logic = FallbackLogic()

    async def recommend(self, request: DispatchRecommendRequest, db: Session, settings: Settings, routing_provider: RoutingProvider) -> DispatchRecommendResponse:
        request_id = get_request_id() or str(ulid.new())
        rec_id = str(ulid.new())
        
        emergency_data = emergency_service.process_intake(request.emergency, db)
        
        try:
            priority_res = self.priority_engine.predict(emergency_data["features"])
            p_fallback = False
            p_reason = None
        except PriorityModelUnavailableError:
            priority_res = self._fallback_priority(request.emergency)
            p_fallback = True
            p_reason = "Priority model unavailable"
            
        ambs = ambulance_service.get_all_ambulances(db)
        if request.ambulance_pool:
            ambs = [a for a in ambs if a.id in request.ambulance_pool]
            
        # required_capabilities: derive from emergency type if needed; pass None for V1 (no mandatory capability mapping yet)
        filter_res = filtering_service.filter_candidates(ambs, None, request.emergency.latitude, request.emergency.longitude)
        
        if not filter_res.feasible:
            raise NoFeasibleCandidatesError("No feasible ambulances available")
            
        context = {"traffic_level": "MEDIUM"}
        eta_candidates = await eta_service.predict_eta_batch(filter_res.feasible, request.emergency.latitude, request.emergency.longitude, context, routing_provider)
        
        ranked = ranking_service.rank(eta_candidates, request.emergency, context, settings)
        
        if not ranked:
            raise NoFeasibleCandidatesError("Ranking returned no results")
            
        selected = ranked[0]
        alternatives = ranked[1:3]
        
        explanation = explanation_service.generate(selected, alternatives, filter_res.rejected, request.emergency, p_fallback, {"eta_weight": settings.ranking_eta_weight})
        
        resp = DispatchRecommendResponse(
            request_id=request_id,
            timestamp=datetime.utcnow(),
            fallback_used=p_fallback,
            fallback_reason=p_reason,
            emergency_id=emergency_data["emergency_id"],
            priority=priority_res,
            selected_ambulance=selected,
            alternatives=alternatives,
            rejected_candidates=filter_res.rejected,
            explanation=explanation,
            model_versions=model_registry.model_versions
        )
        
        dispatch_repository.create_recommendation(db, {
            "id": rec_id,
            "request_id": request_id,
            "emergency_id": emergency_data["emergency_id"],
            "selected_ambulance_id": selected.ambulance_id,
            "priority_class": priority_res.priority_class,
            "priority_score": priority_res.priority_score,
            "eta_minutes": selected.eta_minutes,
            "ranking_score": selected.ranking_score,
            "fallback_used": p_fallback,
            "fallback_reason": p_reason,
            "model_versions": model_registry.model_versions,
            "ranking_factors": {"eta_weight": settings.ranking_eta_weight},
            "alternatives_json": [a.model_dump() for a in alternatives],
            "explanation_json": explanation.model_dump(),
            "api_version": "v1"
        })
        
        audit_service.log_recommendation(db, request_id, rec_id, emergency_data["emergency_id"], selected.ambulance_id, priority_res.priority_class, p_fallback, model_registry.model_versions, {"eta_weight": settings.ranking_eta_weight}, "v1")
        
        return resp

    def _fallback_priority(self, req: "EmergencyIntakeRequest") -> PriorityResult:
        score_map = {"CRITICAL": 0.9, "HIGH": 0.7, "MEDIUM": 0.5, "LOW": 0.3}
        return PriorityResult(
            priority_class=req.severity,
            priority_score=score_map.get(req.severity, 0.5),
            confidence_note="Rule-based fallback based on severity",
            evidence_features={},
            model_version="fallback-rule-v1",
            fallback_used=True
        )

    async def approve(self, request: DispatchApproveRequest, db: Session, settings: Settings) -> DispatchDecisionResponse:
        rec = dispatch_repository.get_recommendation(db, request.recommendation_id)
        if not rec:
            raise ValueError("Recommendation not found")
            
        decision_id = str(ulid.new())
        decision = dispatch_repository.create_decision(db, {
            "id": decision_id,
            "recommendation_id": request.recommendation_id,
            "dispatcher_id": request.dispatcher_id,
            "action": "APPROVED",
            "final_ambulance_id": rec.selected_ambulance_id,
            "ai_recommendation_accepted": True,
            "override_reason": None,
            "action_timestamp": datetime.utcnow()
        })
        
        audit_service.log_approval(db, get_request_id() or "unknown", rec.id, request.dispatcher_id, rec.selected_ambulance_id)
        
        return DispatchDecisionResponse(
            decision_id=decision_id,
            recommendation_id=rec.id,
            action="APPROVED",
            final_ambulance_id=rec.selected_ambulance_id,
            ai_recommendation_accepted=True,
            override_reason=None,
            action_timestamp=decision.action_timestamp
        )

    async def override(self, request: DispatchOverrideRequest, db: Session, settings: Settings) -> DispatchDecisionResponse:
        rec = dispatch_repository.get_recommendation(db, request.recommendation_id)
        if not rec:
            raise ValueError("Recommendation not found")
            
        decision_id = str(ulid.new())
        decision = dispatch_repository.create_decision(db, {
            "id": decision_id,
            "recommendation_id": request.recommendation_id,
            "dispatcher_id": request.dispatcher_id,
            "action": "OVERRIDDEN",
            "final_ambulance_id": request.override_ambulance_id,
            "ai_recommendation_accepted": False,
            "override_reason": request.override_reason,
            "action_timestamp": datetime.utcnow()
        })
        
        audit_service.log_override(db, get_request_id() or "unknown", rec.id, request.dispatcher_id, request.override_ambulance_id, request.override_reason)
        
        return DispatchDecisionResponse(
            decision_id=decision_id,
            recommendation_id=rec.id,
            action="OVERRIDDEN",
            final_ambulance_id=request.override_ambulance_id,
            ai_recommendation_accepted=False,
            override_reason=request.override_reason,
            action_timestamp=decision.action_timestamp
        )

dispatch_service = DispatchService()
