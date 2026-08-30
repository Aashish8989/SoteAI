import pytest
from datetime import datetime
from app.schemas.ambulance import AmbulanceRecord
from app.services.filtering_service import filtering_service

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

def test_filter_excludes_unavailable_ambulances(mock_ambulances):
    records = to_records(mock_ambulances)
    result = filtering_service.filter_candidates(records, None, -1.286, 36.817)
    assert not any(a["ambulance_id"] == "AMB-003" for a in result.feasible)

def test_filter_excludes_maintenance_ambulances(mock_ambulances):
    records = to_records(mock_ambulances)
    result = filtering_service.filter_candidates(records, None, -1.286, 36.817)
    assert not any(a["ambulance_id"] == "AMB-004" for a in result.feasible)

def test_filter_returns_rejection_reasons(mock_ambulances):
    records = to_records(mock_ambulances)
    result = filtering_service.filter_candidates(records, ["NICU"], -1.286, 36.817)
    # Filter candidates has None required_capabilities in V1 dispatch, but filtering_service itself handles it
    assert all(len(r.rejection_reasons) > 0 for r in result.rejected)

def test_filter_does_not_silently_discard(mock_ambulances):
    records = to_records(mock_ambulances)
    result = filtering_service.filter_candidates(records, None, -1.286, 36.817)
    assert len(result.feasible) + len(result.rejected) == len(mock_ambulances)

def test_filter_by_capability_excludes_incompatible(mock_ambulances):
    records = to_records(mock_ambulances)
    result = filtering_service.filter_candidates(records, ["NICU"], -1.286, 36.817)
    assert len(result.feasible) == 1
    assert result.feasible[0]["ambulance_id"] == "AMB-005"

def test_filter_by_capability_no_requirement(mock_ambulances):
    records = to_records(mock_ambulances)
    result = filtering_service.filter_candidates(records, None, -1.286, 36.817)
    assert any(a["ambulance_id"] == "AMB-002" for a in result.feasible)

def test_filter_by_invalid_location(mock_ambulances):
    records = to_records(mock_ambulances)
    bad_amb = records[0]
    bad_amb.latitude = 0.0
    bad_amb.longitude = 0.0
    result = filtering_service.filter_candidates([bad_amb], None, -1.286, 36.817)
    assert len(result.feasible) == 0

def test_filter_by_current_assignment(mock_ambulances):
    records = to_records(mock_ambulances)
    result = filtering_service.filter_candidates(records, None, -1.286, 36.817)
    assert not any(a["current_assignment_id"] is not None for a in result.feasible)

def test_filter_is_deterministic(mock_ambulances):
    records = to_records(mock_ambulances)
    res1 = filtering_service.filter_candidates(records, ["ALS"], -1.286, 36.817)
    res2 = filtering_service.filter_candidates(records, ["ALS"], -1.286, 36.817)
    assert [a["ambulance_id"] for a in res1.feasible] == [a["ambulance_id"] for a in res2.feasible]
