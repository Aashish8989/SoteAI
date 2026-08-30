from pydantic import BaseModel
from datetime import datetime
from app.schemas.dispatch import Explanation

class ExplainRequest(BaseModel):
    recommendation_id: str

class ExplainResponse(BaseModel):
    recommendation_id: str
    explanation: Explanation
    generated_at: datetime
