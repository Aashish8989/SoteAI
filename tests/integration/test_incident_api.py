import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

@pytest.fixture
def auth_headers():
    return {"X-API-Key": "test-api-key-123"}

def test_analyze_video_requires_auth():
    resp = client.post("/api/v1/incident/analyze-video", json={"video_url": "https://cloudinary.com/test.mp4"})
    assert resp.status_code == 401

def test_analyze_video_invalid_key():
    resp = client.post("/api/v1/incident/analyze-video", json={"video_url": "https://cloudinary.com/test.mp4"}, headers={"X-API-Key": "wrong"})
    assert resp.status_code == 401

def test_analyze_video_real_accident_classification(auth_headers):
    payload = {
        "video_url": "https://res.cloudinary.com/demo/video/upload/v1234/real_crash_on_highway.mp4",
        "latitude": -1.286389,
        "longitude": 36.817223
    }
    resp = client.post("/api/v1/incident/analyze-video", json=payload, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["video_url"] == payload["video_url"]
    assert data["risk_assessment"]["is_risk"] is True
    assert data["risk_assessment"]["risk_level"] == "CRITICAL"
    assert data["authenticity_assessment"]["is_real"] is True
    assert data["authenticity_assessment"]["authenticity_score"] > 0.90
    assert len(data["fir_report"]["fir_number"]) > 0
    assert "ALS" in data["fir_report"]["recommended_action"]

def test_analyze_video_staged_accident_classification(auth_headers):
    payload = {
        "video_url": "https://res.cloudinary.com/demo/video/upload/v1234/staged_insurance_fraud_test.mp4",
        "latitude": -1.286389,
        "longitude": 36.817223
    }
    resp = client.post("/api/v1/incident/analyze-video", json=payload, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["risk_assessment"]["is_risk"] is False
    assert data["authenticity_assessment"]["is_real"] is False
    assert data["authenticity_assessment"]["authenticity_score"] < 0.20
    assert len(data["authenticity_assessment"]["staged_indicators"]) > 0
    assert "Decline" in data["fir_report"]["recommended_action"]

def test_analyze_video_fallback(auth_headers):
    payload = {
        "video_url": "https://res.cloudinary.com/demo/video/upload/v1234/random_filename.mp4"
    }
    resp = client.post("/api/v1/incident/analyze-video", json=payload, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "request_id" in data
    assert "fir_report" in data
    assert "risk_assessment" in data
