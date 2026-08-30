from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.schemas.ambulance import AmbulanceListResponse
from app.services.ambulance_service import ambulance_service
from app.db.base import get_db
from app.core.security import get_api_key

router = APIRouter(dependencies=[Depends(get_api_key)])

@router.get("", response_model=AmbulanceListResponse)
def get_ambulances(status: str | None = None, db: Session = Depends(get_db)):
    ambulance_service.seed_demo_ambulances(db)
    
    ambs = ambulance_service.get_all_ambulances(db, status_filter=status)
    return AmbulanceListResponse(
        items=ambs,
        total=len(ambs),
        available_count=sum(1 for a in ambs if a.status == "AVAILABLE")
    )
