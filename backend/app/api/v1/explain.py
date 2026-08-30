from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from app.schemas.explain import ExplainRequest, ExplainResponse
from app.schemas.dispatch import Explanation
from app.repositories.dispatch_repository import dispatch_repository
from app.db.base import get_db
from app.core.security import get_api_key

router = APIRouter(dependencies=[Depends(get_api_key)])

@router.post("", response_model=ExplainResponse)
def explain_recommendation(request: ExplainRequest, db: Session = Depends(get_db)):
    rec = dispatch_repository.get_recommendation(db, request.recommendation_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Recommendation not found")
        
    return ExplainResponse(
        recommendation_id=rec.id,
        explanation=Explanation.model_validate(rec.explanation_json),
        generated_at=datetime.utcnow()
    )
