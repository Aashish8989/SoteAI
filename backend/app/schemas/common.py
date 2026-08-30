from pydantic import BaseModel

class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    timestamp: str

class ReadinessResponse(BaseModel):
    status: str
    model_artifacts_ok: bool
    db_ok: bool
    details: dict

class PaginationParams(BaseModel):
    skip: int = 0
    limit: int = 100
