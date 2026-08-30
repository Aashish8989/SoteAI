import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_no_auth_required():
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200

def test_dispatch_requires_auth(mock_emergency_request):
    resp = client.post("/api/v1/dispatch/recommend", json={"emergency": mock_emergency_request})
    assert resp.status_code == 401

def test_invalid_api_key_rejected(mock_emergency_request):
    resp = client.post("/api/v1/dispatch/recommend", json={"emergency": mock_emergency_request}, headers={"X-API-Key": "wrong"})
    assert resp.status_code == 401

def test_valid_api_key_accepted(mock_emergency_request):
    resp = client.post("/api/v1/dispatch/recommend", json={"emergency": mock_emergency_request}, headers={"X-API-Key": "test-api-key-123"})
    assert resp.status_code != 401

def test_api_key_not_in_response_body(mock_emergency_request):
    resp = client.post("/api/v1/dispatch/recommend", json={"emergency": mock_emergency_request}, headers={"X-API-Key": "test-api-key-123"})
    assert "test-api-key-123" not in resp.text
