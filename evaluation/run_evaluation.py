"""
Master evaluation runner
"""
import json
import numpy as np
import datetime
from pathlib import Path
import random
import math

from training.priority.evaluate import evaluate_priority_model
from training.eta.evaluate import evaluate_eta_model
from evaluation.baseline import NearestAmbulanceBaseline

def simulate_dispatch_scenarios(num_scenarios=100):
    baseline_selector = NearestAmbulanceBaseline()
    
    scenarios = []
    baseline_selections = []
    sote_selections = []
    
    for _ in range(num_scenarios):
        # Emergency location
        e_lat = random.uniform(34.0, 34.1)
        e_lon = random.uniform(-118.3, -118.2)
        
        # Generate fleet
        fleet = []
        for i in range(10):
            # 80% available
            is_avail = random.random() < 0.8
            lat = random.uniform(34.0, 34.1)
            lon = random.uniform(-118.3, -118.2)
            dist = baseline_selector.haversine(e_lat, e_lon, lat, lon)
            
            # SOTE AI logic: we'll simulate an ETA score that occasionally differs from just distance
            eta = (dist / 60.0) * 60 + random.gauss(0, 1.5)
            eta = max(0.5, eta)
            
            fleet.append({
                "id": f"AMB_{i}",
                "lat": lat,
                "lon": lon,
                "is_available": is_avail,
                "status": "AVAILABLE" if is_avail else "BUSY",
                "simulated_eta": eta,
                "dist": dist
            })
            
        # Baseline select
        baseline_cand = baseline_selector.select(e_lat, e_lon, fleet)
        
        # SOTE AI select (simplified ranking by ETA score)
        available = [c for c in fleet if c.get("is_available") and c.get("status") == "AVAILABLE"]
        if available:
            sote_cand = sorted(available, key=lambda x: x["simulated_eta"])[0]
        else:
            sote_cand = None
            
        if baseline_cand and sote_cand:
            baseline_selections.append(baseline_cand)
            sote_selections.append(sote_cand)
            
    # Compare
    valid = len(baseline_selections)
    if valid == 0:
        return {}
        
    top_1_sote = 0
    mean_eta_diff = 0.0
    equal_or_better_count = 0
    
    for b_cand, s_cand in zip(baseline_selections, sote_selections):
        if s_cand["id"] == b_cand["id"]:
            top_1_sote += 1
            
        b_eta = b_cand["simulated_eta"]
        s_eta = s_cand["simulated_eta"]
        
        mean_eta_diff += (b_eta - s_eta)
        if s_eta <= b_eta:
            equal_or_better_count += 1
            
    mean_eta_diff /= valid
    top_1_rate = top_1_sote / valid
    better_rate = equal_or_better_count / valid
    
    return {
        "top_1_selection_rate_vs_baseline": top_1_rate,
        "mean_eta_difference": mean_eta_diff,
        "percentage_equal_or_better_eta": better_rate
    }

def main():
    print("NOTE: All evaluation performed on SYNTHETIC_DEMO_DATA. No claim of real EMS performance.")
    
    # 1 & 2 done via imports, but we need the JSON outputs so we can just re-run them
    evaluate_priority_model()
    evaluate_eta_model()
    
    results_dir = Path("c:/sote AI/sote-ai/evaluation/results")
    
    # Load them
    try:
        with open(results_dir / "priority_evaluation.json", "r") as f:
            priority_res = json.load(f)
    except FileNotFoundError:
        priority_res = {}
        
    try:
        with open(results_dir / "eta_evaluation.json", "r") as f:
            eta_res = json.load(f)
    except FileNotFoundError:
        eta_res = {}
        
    # 3 & 4. Simulation
    sim_res = simulate_dispatch_scenarios()
    
    # 5. Full report
    report = {
        "report_timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "data_source": "SYNTHETIC_DEMO_DATA",
        "priority_model_evaluation": priority_res.get("metrics", {}),
        "eta_model_evaluation": eta_res.get("metrics", {}),
        "dispatch_simulation_vs_baseline": sim_res,
        "fleet_utilization": "not_evaluated — real dispatch outcome data not available",
        "coverage": "not_evaluated — real geographic coverage data not available",
        "disclaimer": "All evaluation performed on SYNTHETIC_DEMO_DATA. No claim of real EMS performance."
    }
    
    out_path = results_dir / "full_evaluation_report.json"
    with open(out_path, "w") as f:
        json.dump(report, f, indent=2)
        
    print(f"Master evaluation report exported to {out_path}")

if __name__ == "__main__":
    main()
