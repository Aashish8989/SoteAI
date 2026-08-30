import pytest
from app.ai.ranking.engine import RankingEngine
from app.core.config import get_settings

def test_ranking_returns_correct_count(mock_ambulances):
    engine = RankingEngine()
    settings = get_settings()
    # convert mock_ambulances keys
    cands = []
    for a in mock_ambulances:
        cands.append({
            "ambulance_id": a["ambulance_id"],
            "eta_minutes": 10.0,
            "distance_km": 5.0,
            "capabilities": a["capabilities"],
            "status": a["status"]
        })
    ranked = engine.rank_candidates(cands, {}, settings)
    assert len(ranked) == len(mock_ambulances)

def test_ranking_lower_eta_ranks_higher():
    engine = RankingEngine()
    settings = get_settings()
    cands = [
        {"ambulance_id": "1", "eta_minutes": 10.0, "distance_km": 5.0, "capabilities": [], "status": "AVAILABLE"},
        {"ambulance_id": "2", "eta_minutes": 5.0, "distance_km": 5.0, "capabilities": [], "status": "AVAILABLE"}
    ]
    ranked = engine.rank_candidates(cands, {}, settings)
    assert ranked[0].ambulance_id == "2"

def test_ranking_closer_ambulance_ranks_higher():
    engine = RankingEngine()
    settings = get_settings()
    cands = [
        {"ambulance_id": "1", "eta_minutes": 10.0, "distance_km": 15.0, "capabilities": [], "status": "AVAILABLE"},
        {"ambulance_id": "2", "eta_minutes": 10.0, "distance_km": 5.0, "capabilities": [], "status": "AVAILABLE"}
    ]
    ranked = engine.rank_candidates(cands, {}, settings)
    assert ranked[0].ambulance_id == "2"

def test_ranking_score_between_0_and_1(mock_ambulances):
    engine = RankingEngine()
    settings = get_settings()
    cands = []
    for a in mock_ambulances:
        cands.append({
            "ambulance_id": a["ambulance_id"],
            "eta_minutes": 10.0,
            "distance_km": 5.0,
            "capabilities": a["capabilities"],
            "status": a["status"]
        })
    ranked = engine.rank_candidates(cands, {}, settings)
    for r in ranked:
        assert 0.0 <= r.ranking_score <= 1.0

def test_ranking_weights_sum_to_1():
    settings = get_settings()
    total = (settings.ranking_eta_weight + settings.ranking_capability_weight + 
             settings.ranking_availability_weight + settings.ranking_distance_weight + 
             settings.ranking_hospital_suitability_weight)
    assert abs(total - 1.0) < 1e-5

def test_tie_breaking_is_deterministic():
    engine = RankingEngine()
    settings = get_settings()
    cands = [
        {"ambulance_id": "B", "eta_minutes": 5.0, "distance_km": 5.0, "capabilities": [], "status": "AVAILABLE"},
        {"ambulance_id": "A", "eta_minutes": 5.0, "distance_km": 5.0, "capabilities": [], "status": "AVAILABLE"}
    ]
    r1 = engine.rank_candidates(cands, {}, settings)
    r2 = engine.rank_candidates(cands, {}, settings)
    assert r1[0].ambulance_id == r2[0].ambulance_id
    # alphanumeric tie breaker should pick A over B
    assert r1[0].ambulance_id == "A"

def test_ranking_first_is_rank_1(mock_ambulances):
    engine = RankingEngine()
    settings = get_settings()
    cands = []
    for a in mock_ambulances:
        cands.append({
            "ambulance_id": a["ambulance_id"],
            "eta_minutes": 10.0,
            "distance_km": 5.0,
            "capabilities": a["capabilities"],
            "status": a["status"]
        })
    ranked = engine.rank_candidates(cands, {}, settings)
    assert ranked[0].rank == 1

def test_single_candidate_ranking():
    engine = RankingEngine()
    settings = get_settings()
    ranked = engine.rank_candidates([{"ambulance_id": "1", "eta_minutes": 5.0, "distance_km": 5.0, "capabilities": [], "status": "AVAILABLE"}], {}, settings)
    assert len(ranked) == 1
    assert ranked[0].rank == 1
