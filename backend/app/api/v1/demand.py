from fastapi import APIRouter, Depends
from app.schemas.demand import DemandForecastRequest, DemandForecastResponse
from app.services.demand_service import demand_service
from app.core.security import get_api_key

router = APIRouter(dependencies=[Depends(get_api_key)])

@router.post("/forecast", response_model=DemandForecastResponse)
def forecast_demand(request: DemandForecastRequest):
    return demand_service.forecast(request)
