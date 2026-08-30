"""
pytest configuration and shared fixtures for SOTE AI test suite.
"""
import pytest
from unittest.mock import Mock
from app.core.config import get_settings, Settings
from app.main import app
from app.db.base import Base, engine, SessionLocal
from app.db.seed import seed_demo_data

# Override settings globally for testing
test_settings = Settings(
    secret_api_key="test-api-key-123",
    use_sqlite=True,
    database_url_sqlite="sqlite:///./soteai_test.db",
    ranking_eta_weight=0.35,
    ranking_capability_weight=0.25,
    ranking_availability_weight=0.20,
    ranking_distance_weight=0.10,
    ranking_hospital_suitability_weight=0.10,
    hospital_suitability_enabled=False
)
test_settings.normalize_weights()

app.dependency_overrides[get_settings] = lambda: test_settings

@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_demo_data(db)
    finally:
        db.close()
    yield

@pytest.fixture
def settings():
    return test_settings

@pytest.fixture
def mock_ambulances():
    return [
        {"ambulance_id": "AMB-001", "latitude": -1.290, "longitude": 36.820, "is_available": True, "status": "AVAILABLE", "capabilities": ["ALS", "BLS"], "equipment": {}, "current_assignment_id": None, "max_speed_kmh": 80.0},
        {"ambulance_id": "AMB-002", "latitude": -1.300, "longitude": 36.810, "is_available": True, "status": "AVAILABLE", "capabilities": ["BLS"], "equipment": {}, "current_assignment_id": None, "max_speed_kmh": 70.0},
        {"ambulance_id": "AMB-003", "latitude": -1.280, "longitude": 36.830, "is_available": False, "status": "DISPATCHED", "capabilities": ["ALS", "BLS"], "equipment": {}, "current_assignment_id": "EMG-999", "max_speed_kmh": 80.0},
        {"ambulance_id": "AMB-004", "latitude": -1.310, "longitude": 36.800, "is_available": True, "status": "MAINTENANCE", "capabilities": ["BLS"], "equipment": {}, "current_assignment_id": None, "max_speed_kmh": 70.0},
        {"ambulance_id": "AMB-005", "latitude": -1.270, "longitude": 36.840, "is_available": True, "status": "AVAILABLE", "capabilities": ["ALS", "BLS", "NICU"], "equipment": {}, "current_assignment_id": None, "max_speed_kmh": 85.0},
    ]

@pytest.fixture
def emergency_location():
    return {"latitude": -1.286389, "longitude": 36.817223}

@pytest.fixture
def mock_emergency_request():
    return {
        "emergency_type": "CARDIAC",
        "severity": "CRITICAL",
        "latitude": -1.286389,
        "longitude": 36.817223,
        "patient_age": 45,
        "consciousness_status": "UNCONSCIOUS"
    }

@pytest.fixture
def mock_dispatch_response():
    return {
        "ai_name": "SOTE AI",
        "request_id": "req-1234",
        "selected_ambulance": "AMB-001",
        "priority": "CRITICAL",
        "explanation": "AMB-001 is nearest and has ALS capabilities.",
        "fallback_used": False,
        "dispatcher_action_required": True
    }
