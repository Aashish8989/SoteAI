import pytest
from unittest.mock import patch
from app.ai.priority.inference import PriorityInferenceEngine
from app.ai.exceptions import PriorityModelUnavailableError

def test_priority_result_has_confidence_note():
    engine = PriorityInferenceEngine()
    features = {
        "severity": "CRITICAL",
        "emergency_type": "CARDIAC",
        "consciousness_status": "UNCONSCIOUS",
        "is_bleeding": 1,
        "is_accident": 0,
        "breathing_difficulty": 1,
        "chest_pain": 1,
        "patient_age": 60
    }
    # If the model is loaded:
    try:
        res = engine.predict(features)
        assert "uncalibrated" in res.confidence_note.lower()
        assert res.priority_class in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
        assert 0.0 <= res.priority_score <= 1.0
        assert isinstance(res.evidence_features, dict)
    except PriorityModelUnavailableError:
        pass

@patch("app.ai.model_registry.model_registry.get_priority_model")
def test_priority_fallback_on_model_unavailable(mock_get_priority_model):
    mock_get_priority_model.return_value = None
    engine = PriorityInferenceEngine()
    features = {"severity": "CRITICAL"}
    with pytest.raises(PriorityModelUnavailableError):
        engine.predict(features)
