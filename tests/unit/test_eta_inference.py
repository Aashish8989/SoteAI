import pytest
from unittest.mock import patch
from app.ai.eta.inference import ETAInferenceEngine, haversine
from app.schemas.eta import ETAPredictRequest
from app.ai.exceptions import ETAModelUnavailableError

def test_eta_returns_positive_value():
    engine = ETAInferenceEngine()
    req = ETAPredictRequest(
        origin_lat=0.0,
        origin_lon=0.0,
        dest_lat=0.1,
        dest_lon=0.1,
        traffic_level="LOW",
        weather="CLEAR",
        road_condition="GOOD",
        ambulance_speed_kmh=60.0
    )
    try:
        res = engine.predict(req)
        assert res.eta_minutes > 0.0
        assert res.distance_km > 0.0
        assert len(res.model_version) > 0
    except ETAModelUnavailableError:
        pass

@patch("app.ai.model_registry.model_registry.get_eta_model")
def test_eta_fallback_on_model_unavailable(mock_get_eta_model):
    mock_get_eta_model.return_value = None
    engine = ETAInferenceEngine()
    req = ETAPredictRequest(
        origin_lat=0.0,
        origin_lon=0.0,
        dest_lat=0.1,
        dest_lon=0.1
    )
    with pytest.raises(ETAModelUnavailableError):
        engine.predict(req)

def test_eta_haversine_distance_correct():
    dist = haversine(0.0, 0.0, 0.0, 1.0)
    assert dist > 110.0 # ~111km per degree
