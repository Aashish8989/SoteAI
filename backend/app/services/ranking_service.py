from app.core.config import Settings
from app.schemas.dispatch import RankedAmbulance
from app.schemas.emergency import EmergencyIntakeRequest
from app.ai.ranking.engine import RankingEngine

class RankingService:
    def __init__(self):
        self.engine = RankingEngine()

    def rank(self, feasible_candidates: list[dict], emergency: EmergencyIntakeRequest, context: dict, settings: Settings) -> list[RankedAmbulance]:
        return self.engine.rank_candidates(feasible_candidates, context, settings)

ranking_service = RankingService()
