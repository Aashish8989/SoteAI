from app.schemas.dispatch import RankedAmbulance, RejectedCandidate, Explanation
from app.schemas.emergency import EmergencyIntakeRequest
from app.ai.explanation.engine import ExplanationEngine

class ExplanationService:
    def __init__(self):
        self.engine = ExplanationEngine()

    def generate(self, selected: RankedAmbulance, alternatives: list[RankedAmbulance], rejected: list[RejectedCandidate], emergency: EmergencyIntakeRequest, fallback_used: bool, ranking_factors: dict) -> Explanation:
        return self.engine.explain(selected, alternatives, rejected, emergency, fallback_used, ranking_factors)

explanation_service = ExplanationService()
