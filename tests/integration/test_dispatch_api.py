import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

@pytest.fixture
def auth_headers():
    return {"X-API-Key": "test-api-key-123"}

def test_dispatch_recommend_returns_200(auth_headers, mock_emergency_request):
    resp = client.post("/api/v1/dispatch/recommend", json={"emergency": mock_emergency_request}, headers=auth_headers)
    assert resp.status_code == 200

def test_dispatch_recommend_response_has_required_fields(auth_headers, mock_emergency_request):
    resp = client.post("/api/v1/dispatch/recommend", json={"emergency": mock_emergency_request}, headers=auth_headers)
    data = resp.json()
    assert "ai_name" in data
    assert "request_id" in data
    assert "selected_ambulance" in data
    assert "priority" in data
    assert "explanation" in data
    assert "fallback_used" in data

def test_dispatch_recommend_ai_name_is_sote_ai(auth_headers, mock_emergency_request):
    resp = client.post("/api/v1/dispatch/recommend", json={"emergency": mock_emergency_request}, headers=auth_headers)
    assert resp.json()["ai_name"] == "SOTE AI"

def test_dispatch_recommend_has_dispatcher_action_required(auth_headers, mock_emergency_request):
    resp = client.post("/api/v1/dispatch/recommend", json={"emergency": mock_emergency_request}, headers=auth_headers)
    assert resp.json()["dispatcher_action_required"] is True

def test_dispatch_recommend_returns_request_id(auth_headers, mock_emergency_request):
    resp = client.post("/api/v1/dispatch/recommend", json={"emergency": mock_emergency_request}, headers=auth_headers)
    assert len(resp.json()["request_id"]) > 0

def test_dispatch_approve_workflow(auth_headers, mock_emergency_request):
    resp1 = client.post("/api/v1/dispatch/recommend", json={"emergency": mock_emergency_request}, headers=auth_headers)
    assert resp1.status_code == 200
    req_id = resp1.json()["request_id"]
    resp2 = client.post("/api/v1/dispatch/approve", json={"recommendation_id": req_id, "dispatcher_id": "DISPATCHER_001"}, headers=auth_headers)
    assert resp2.status_code == 200

def test_dispatch_override_requires_reason(auth_headers):
    resp = client.post("/api/v1/dispatch/override", json={"recommendation_id": "123", "override_ambulance_id": "AMB-001", "override_reason": ""}, headers=auth_headers)
    assert resp.status_code == 422

def test_dispatch_override_reason_too_short(auth_headers):
    resp = client.post("/api/v1/dispatch/override", json={"recommendation_id": "123", "override_ambulance_id": "AMB-001", "override_reason": "short"}, headers=auth_headers)
    assert resp.status_code == 422
