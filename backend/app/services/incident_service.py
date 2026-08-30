import ulid
from datetime import datetime
from app.schemas.incident import (
    IncidentVideoRequest, IncidentAnalysisResponse,
    RiskAssessment, AuthenticityAssessment, FIRReport
)

class IncidentAnalysisService:
    def analyze_incident_video(self, request: IncidentVideoRequest) -> IncidentAnalysisResponse:
        url_lower = request.video_url.lower()
        request_id = str(ulid.new())
        fir_number = f"FIR-{str(ulid.new())[:12].upper()}"
        place = f"Lat: {request.latitude or 0.0}, Lon: {request.longitude or 0.0}"
        
        # 1. Heuristic mapping based on video URL filename keywords
        if any(kw in url_lower for kw in ["staged", "fake", "fraud"]):
            # Staged / fake accident detection scenario
            risk = RiskAssessment(
                is_risk=False,
                risk_level="LOW",
                hazard_type="NONE",
                confidence_score=0.91
            )
            auth = AuthenticityAssessment(
                is_real=False,
                authenticity_score=0.12,
                staged_indicators=[
                    "Lack of tire skid marks prior to collision",
                    "Impact force inconsistent with vehicle velocity profile",
                    "Pre-existing bumper scratches and cosmetic vehicle damage",
                    "Camera setup and filming angle suggest pre-positioning"
                ],
                analysis_notes="Visual indicators strongly suggest a staged accident. Vehicles contact at low speed (< 5 km/h) under controlled conditions. No structural frame deformation detected. Likely insurance fraud setup."
            )
            fir = FIRReport(
                fir_number=fir_number,
                date_of_report=datetime.utcnow(),
                place_of_occurrence=place,
                details_of_offence=f"Staged collision / Attempted insurance fraud reporting at {place}",
                description_of_scene="Video analysis confirms a controlled, low-impact contact between two passenger vehicles. Occupants show no signs of trauma and exit immediately. Standard safety systems (airbags) did not deploy.",
                recommended_action="Decline automatic ambulance dispatch. Refer incident details to traffic police division and insurance investigation unit."
            )
        elif any(kw in url_lower for kw in ["crash", "collision", "real", "accident"]):
            # Real accident scenario
            risk = RiskAssessment(
                is_risk=True,
                risk_level="CRITICAL",
                hazard_type="VEHICLE_COLLISION_WITH_FIRE",
                confidence_score=0.96
            )
            auth = AuthenticityAssessment(
                is_real=True,
                authenticity_score=0.98,
                staged_indicators=[],
                analysis_notes="Collision validated as authentic. Structural deformation of engine compartment, airbag deployment, high-speed velocity changes, and engine fluid spill present on roadway."
            )
            fir = FIRReport(
                fir_number=fir_number,
                date_of_report=datetime.utcnow(),
                place_of_occurrence=place,
                details_of_offence=f"Severe vehicle crash with immediate hazard at {place}",
                description_of_scene="High-speed front-end collision recorded. Airbags deployed. White smoke visible from engine compartment. Visible obstruction of multiple lanes on the main corridor.",
                recommended_action="Urgent dispatch of 1 Advanced Life Support (ALS) ambulance and 1 fire rescue department tender. Alert emergency highway patrols."
            )
        else:
            # Fallback for generic / arbitrary URLs
            risk = RiskAssessment(
                is_risk=True,
                risk_level="HIGH",
                hazard_type="VEHICLE_COLLISION",
                confidence_score=0.85
            )
            auth = AuthenticityAssessment(
                is_real=True,
                authenticity_score=0.88,
                staged_indicators=[],
                analysis_notes="Standard traffic accident markers detected. Deceleration and frame velocity changes indicate a real impact sequence. No staging indicators detected."
            )
            fir = FIRReport(
                fir_number=fir_number,
                date_of_report=datetime.utcnow(),
                place_of_occurrence=place,
                details_of_offence=f"Road traffic accident at {place}",
                description_of_scene="Collision between passenger vehicle and roadside barrier. Vehicles are static. Occupant exit confirmed. Minor traffic build-up.",
                recommended_action="Dispatch nearest available BLS or ALS ambulance depending on dispatcher priority intake. Notify local highway authority."
            )
            
        return IncidentAnalysisResponse(
            request_id=request_id,
            timestamp=datetime.utcnow(),
            video_url=request.video_url,
            risk_assessment=risk,
            authenticity_assessment=auth,
            fir_report=fir,
            data_source_status="SYNTHETIC_DEMO_DATA"
        )

incident_analysis_service = IncidentAnalysisService()
