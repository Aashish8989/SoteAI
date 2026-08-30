import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

@pytest.fixture
def auth_headers():
    return {"X-API-Key": "test-api-key-123"}

def test_dispatch_response_schema_stable(auth_headers, mock_emergency_request):
    resp = client.post("/api/v1/dispatch/recommend", json={"emergency": mock_emergency_request}, headers=auth_headers)
    assert resp.status_code == 200
    keys = set(resp.json().keys())
    expected = {"ai_name", "request_id", "selected_ambulance", "priority", "explanation", "fallback_used", "dispatcher_action_required", "alternatives"}
    assert expected.issubset(keys)

def test_emergency_latitude_validation(auth_headers, mock_emergency_request):
    req = mock_emergency_request.copy()
    req["latitude"] = 95.0
    resp = client.post("/api/v1/dispatch/recommend", json={"emergency": req}, headers=auth_headers)
    assert resp.status_code == 422

def test_emergency_longitude_validation(auth_headers, mock_emergency_request):
    req = mock_emergency_request.copy()
    req["longitude"] = 185.0
    resp = client.post("/api/v1/dispatch/recommend", json={"emergency": req}, headers=auth_headers)
    assert resp.status_code == 422

def test_missing_required_field_returns_422(auth_headers, mock_emergency_request):
    req = mock_emergency_request.copy()
    del req["emergency_type"]
    resp = client.post("/api/v1/dispatch/recommend", json={"emergency": req}, headers=auth_headers)
    assert resp.status_code == 422

def test_malformed_json_returns_422(auth_headers):
    resp = client.post("/api/v1/dispatch/recommend", data="not json", headers=auth_headers)
    assert resp.status_code == 400 or resp.status_code == 422

def test_error_response_structure(auth_headers, mock_emergency_request):
    req = mock_emergency_request.copy()
    req["latitude"] = 95.0
    resp = client.post("/api/v1/dispatch/recommend", json={"emergency": req}, headers=auth_headers)
    assert "detail" in resp.json() or "message" in resp.json()
