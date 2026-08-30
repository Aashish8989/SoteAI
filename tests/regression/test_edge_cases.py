import pytest
from unittest.mock import patch
from app.schemas.emergency import EmergencyIntakeRequest
from app.services.filtering_service import filtering_service
from app.schemas.ambulance import AmbulanceRecord
from app.ai.priority.inference import PriorityInferenceEngine
from app.ai.eta.inference import ETAInferenceEngine
from app.ai.ranking.engine import RankingEngine
from app.core.config import get_settings
from datetime import datetime
from pydantic import ValidationError

def to_records(mock_ambs):
    return [
        AmbulanceRecord(
            id=a["ambulance_id"],
            ambulance_code=a["ambulance_id"],
            latitude=a["latitude"],
            longitude=a["longitude"],
            is_available=a["is_available"],
            status=a["status"],
            capabilities=a["capabilities"],
            equipment=a["equipment"],
            current_assignment_id=a["current_assignment_id"],
            vehicle_type="VAN",
            max_speed_kmh=a["max_speed_kmh"],
            fuel_level=0.8,
            last_telemetry_at=datetime.utcnow(),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        for a in mock_ambs
    ]

def test_invalid_latitude_too_high():
    with pytest.raises(ValidationError):
        EmergencyIntakeRequest(
            emergency_type="CARDIAC",
            severity="CRITICAL",
            latitude=95.0,
            longitude=0.0,
            consciousness_status="CONSCIOUS"
        )

def test_invalid_latitude_too_low():
    with pytest.raises(ValidationError):
        EmergencyIntakeRequest(
            emergency_type="CARDIAC",
            severity="CRITICAL",
            latitude=-95.0,
            longitude=0.0,
            consciousness_status="CONSCIOUS"
        )

def test_invalid_longitude_too_high():
    with pytest.raises(ValidationError):
        EmergencyIntakeRequest(
            emergency_type="CARDIAC",
            severity="CRITICAL",
            latitude=0.0,
            longitude=181.0,
            consciousness_status="CONSCIOUS"
        )

def test_all_ambulances_unavailable(mock_ambulances):
    records = to_records(mock_ambulances)
    for r in records:
        r.status = "DISPATCHED"
        r.is_available = False
    result = filtering_service.filter_candidates(records, None, -1.286, 36.817)
    assert len(result.feasible) == 0
    assert len(result.rejected) == len(mock_ambulances)

def test_capability_mismatch_all_candidates(mock_ambulances):
    records = to_records(mock_ambulances)
    for r in records:
        r.capabilities = ["BLS"]
    result = filtering_service.filter_candidates(records, ["NICU"], -1.286, 36.817)
    assert len(result.feasible) == 0
    # Check that NICU is mentioned in the rejection reasons of the available/feasible candidates
    for r in result.rejected:
        if r.ambulance_id in ["AMB-001", "AMB-002", "AMB-005"]:
            assert any("NICU" in reason for reason in r.rejection_reasons)

def test_tie_breaking_deterministic():
    engine = RankingEngine()
    settings = get_settings()
    cands = [
        {"ambulance_id": "A", "eta_minutes": 5.0, "distance_km": 5.0, "capabilities": [], "status": "AVAILABLE"},
        {"ambulance_id": "B", "eta_minutes": 5.0, "distance_km": 5.0, "capabilities": [], "status": "AVAILABLE"}
    ]
    r1 = engine.rank_candidates(cands, {}, settings)
    r2 = engine.rank_candidates(cands, {}, settings)
    assert r1[0].ambulance_id == r2[0].ambulance_id
