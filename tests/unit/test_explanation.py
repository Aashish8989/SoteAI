import pytest
from app.ai.explanation.engine import ExplanationEngine
from app.schemas.dispatch import RankedAmbulance, RejectedCandidate
from app.schemas.emergency import EmergencyIntakeRequest

def test_explanation_includes_summary():
    engine = ExplanationEngine()
    selected = RankedAmbulance(
        ambulance_id="AMB-001",
        rank=1,
        ranking_score=0.95,
        eta_minutes=5.0,
        distance_km=2.0,
        capabilities=["ALS"],
        status="AVAILABLE",
        selection_reasons=["Top score"],
        selection_reasons_human="Selected"
    )
    emergency = EmergencyIntakeRequest(
        emergency_type="CARDIAC",
        severity="CRITICAL",
        latitude=-1.286,
        longitude=36.817,
        consciousness_status="CONSCIOUS"
    )
    expl = engine.explain(selected, [], [], emergency, False, {"eta_weight": 0.35})
    assert isinstance(expl.summary, str)
    assert len(expl.summary) > 0
    assert "AMB-001" in expl.summary

def test_fallback_explanation_clearly_states_fallback():
    engine = ExplanationEngine()
    selected = RankedAmbulance(
        ambulance_id="AMB-001",
        rank=1,
        ranking_score=0.95,
        eta_minutes=5.0,
        distance_km=2.0,
        capabilities=["ALS"],
        status="AVAILABLE",
        selection_reasons=["Top score"],
        selection_reasons_human="Selected"
    )
    emergency = EmergencyIntakeRequest(
        emergency_type="CARDIAC",
        severity="CRITICAL",
        latitude=-1.286,
        longitude=36.817,
        consciousness_status="CONSCIOUS"
    )
    expl = engine.explain(selected, [], [], emergency, True, {"eta_weight": 0.35})
    assert "FALLBACK" in expl.summary.upper()
