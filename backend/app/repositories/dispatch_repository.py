from sqlalchemy.orm import Session
from app.models.dispatch_recommendation import DispatchRecommendation
from app.models.dispatch_decision import DispatchDecision
from app.repositories.base_repository import BaseRepository

class DispatchRepository:
    def create_recommendation(self, db: Session, data: dict) -> DispatchRecommendation:
        repo = BaseRepository(DispatchRecommendation)
        return repo.create(db, data)

    def get_recommendation(self, db: Session, id: str) -> DispatchRecommendation | None:
        return db.query(DispatchRecommendation).filter(
            (DispatchRecommendation.id == id) | (DispatchRecommendation.request_id == id)
        ).first()

    def create_decision(self, db: Session, data: dict) -> DispatchDecision:
        repo = BaseRepository(DispatchDecision)
        return repo.create(db, data)

    def get_decision_by_recommendation(self, db: Session, recommendation_id: str) -> DispatchDecision | None:
        return db.query(DispatchDecision).filter(DispatchDecision.recommendation_id == recommendation_id).first()

dispatch_repository = DispatchRepository()
