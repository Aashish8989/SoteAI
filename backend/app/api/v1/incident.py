from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.incident import IncidentVideoRequest, IncidentAnalysisResponse
from app.services.incident_service import incident_analysis_service
from app.core.security import get_api_key

router = APIRouter(dependencies=[Depends(get_api_key)])

@router.post("/analyze-video", response_model=IncidentAnalysisResponse, status_code=status.HTTP_200_OK)
def analyze_video(request: IncidentVideoRequest) -> IncidentAnalysisResponse:
    """
    Analyze incident video (e.g. from Cloudinary URL).
    - Identifies if a risk exists.
    - Assesses if the accident is real or fake (insurance fraud detection).
    - Generates a First Information Report (FIR) text.
    """
    try:
        return incident_analysis_service.analyze_incident_video(request)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Video analysis error: {str(e)}"
        )
