import pytest
from app.ai.fallback.logic import FallbackLogic

def test_fallback_selects_nearest(mock_ambulances):
    fallback = FallbackLogic()
    # convert mock_ambulances
    cands = []
    for a in mock_ambulances:
        cands.append({
            "ambulance_id": a["ambulance_id"],
            "latitude": a["latitude"],
            "longitude": a["longitude"],
            "status": a["status"]
        })
    selected, reason = fallback.select_nearest_available(cands, -1.286, 36.817)
    assert selected["ambulance_id"] == "AMB-001"
    assert "haversine" in reason

def test_fallback_excludes_unavailable(mock_ambulances):
    fallback = FallbackLogic()
    cands = []
    for a in mock_ambulances:
        cands.append({
            "ambulance_id": a["ambulance_id"],
            "latitude": a["latitude"],
            "longitude": a["longitude"],
            "status": "DISPATCHED" if a["ambulance_id"] == "AMB-001" else a["status"]
        })
    selected, reason = fallback.select_nearest_available(cands, -1.286, 36.817)
    assert selected["ambulance_id"] != "AMB-001"

def test_fallback_returns_none_when_no_candidates():
    fallback = FallbackLogic()
    selected, reason = fallback.select_nearest_available([], -1.286, 36.817)
    assert selected is None
    assert "No available candidates" in reason

def test_fallback_not_claimed_as_ml(mock_ambulances):
    fallback = FallbackLogic()
    cands = []
    for a in mock_ambulances:
        cands.append({
            "ambulance_id": a["ambulance_id"],
            "latitude": a["latitude"],
            "longitude": a["longitude"],
            "status": a["status"]
        })
    selected, reason = fallback.select_nearest_available(cands, -1.286, 36.817)
    assert "ml" not in reason.lower()
    assert "nearest" in reason.lower()
