import pytest
from app.services.emergency_service import emergency_service
from app.schemas.emergency import EmergencyIntakeRequest

def test_normalize_emergency_type_valid():
    assert emergency_service.normalize_emergency_type("CARDIAC") == "CARDIAC"

def test_normalize_emergency_type_lowercase():
    assert emergency_service.normalize_emergency_type("cardiac") == "CARDIAC"

def test_normalize_severity_valid():
    assert emergency_service.normalize_severity("CRITICAL") == "CRITICAL"

def test_extract_priority_features_complete(mock_emergency_request):
    req = EmergencyIntakeRequest(
        emergency_type=mock_emergency_request["emergency_type"],
        severity=mock_emergency_request["severity"],
        latitude=mock_emergency_request["latitude"],
        longitude=mock_emergency_request["longitude"],
        patient_age=mock_emergency_request["patient_age"],
        consciousness_status=mock_emergency_request["consciousness_status"],
        chest_pain=True
    )
    features = emergency_service.extract_priority_features(req)
    assert "patient_age" in features
    assert features["patient_age"] == 45
    assert features["chest_pain"] is True

def test_extract_priority_features_missing_age(mock_emergency_request):
    req = EmergencyIntakeRequest(
        emergency_type=mock_emergency_request["emergency_type"],
        severity=mock_emergency_request["severity"],
        latitude=mock_emergency_request["latitude"],
        longitude=mock_emergency_request["longitude"],
        patient_age=None,
        consciousness_status=mock_emergency_request["consciousness_status"]
    )
    features = emergency_service.extract_priority_features(req)
    assert features.get("patient_age") is None
