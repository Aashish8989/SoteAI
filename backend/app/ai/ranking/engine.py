from app.core.config import Settings
from app.schemas.dispatch import RankedAmbulance
import math

class RankingEngine:
    def rank_candidates(self, candidates: list[dict], emergency_context: dict, settings: Settings) -> list[RankedAmbulance]:
        if not candidates:
            return []

        ranked_list = []
        
        max_eta = max([c.get('eta_minutes') if c.get('eta_minutes') is not None else 60.0 for c in candidates]) if candidates else 60.0
        max_dist = max([c.get('distance_km') if c.get('distance_km') is not None else 10.0 for c in candidates]) if candidates else 10.0
        
        for cand in candidates:
            cand_eta = cand.get('eta_minutes')
            if cand_eta is None:
                cand_eta = max_eta
            eta_score = 1.0 - (cand_eta / max_eta) if max_eta > 0 else 1.0
            
            cand_dist = cand.get('distance_km')
            if cand_dist is None:
                cand_dist = max_dist
            dist_score = 1.0 - (cand_dist / max_dist) if max_dist > 0 else 1.0
            
            req_caps = emergency_context.get('required_capabilities', [])
            cap_score = 1.0
            if req_caps:
                match_count = sum(1 for c in req_caps if c in cand.get('capabilities', []))
                cap_score = match_count / len(req_caps)
                
            avail_score = 1.0 if cand.get('status') == 'AVAILABLE' else 0.8
            hosp_score = cand.get('hospital_suitability_score', 0.5) if settings.hospital_suitability_enabled else 0.0

            total_score = (
                eta_score * settings.ranking_eta_weight +
                cap_score * settings.ranking_capability_weight +
                avail_score * settings.ranking_availability_weight +
                dist_score * settings.ranking_distance_weight +
                hosp_score * settings.ranking_hospital_suitability_weight
            )

            cand['ranking_score'] = total_score
            cand['factors'] = {
                'eta_score': eta_score,
                'cap_score': cap_score,
                'avail_score': avail_score,
                'dist_score': dist_score,
                'hosp_score': hosp_score
            }
            
        sorted_cands = sorted(candidates, key=lambda x: (-x['ranking_score'], x['ambulance_id']))
        
        for idx, cand in enumerate(sorted_cands):
            ranked_list.append(
                RankedAmbulance(
                    ambulance_id=cand['ambulance_id'],
                    rank=idx + 1,
                    ranking_score=cand['ranking_score'],
                    eta_minutes=cand.get('eta_minutes'),
                    distance_km=cand.get('distance_km'),
                    capabilities=cand.get('capabilities', []),
                    status=cand.get('status', 'AVAILABLE'),
                    selection_reasons=[f"Top score: {cand['ranking_score']:.2f}"],
                    selection_reasons_human=f"Selected due to balanced score: {cand['ranking_score']:.2f}"
                )
            )
            
        return ranked_list
