"""
SYNTHETIC DATA GENERATOR — Zone Demand Records
DISCLAIMER: SYNTHETIC_DEMO_DATA. Not real incident data.
"""
import pandas as pd
import numpy as np
from pathlib import Path
import datetime

def generate_demand_data(num_samples=5000, output_path="c:/sote AI/sote-ai/data/synthetic/demand_records_synthetic.csv"):
    np.random.seed(42)
    
    zones = ["ZONE_A", "ZONE_B", "ZONE_C", "ZONE_D", "ZONE_E"]
    zone_coords = {
        "ZONE_A": (34.0522, -118.2437),
        "ZONE_B": (34.0522, -118.2537),
        "ZONE_C": (34.0622, -118.2437),
        "ZONE_D": (34.0622, -118.2537),
        "ZONE_E": (34.0422, -118.2437)
    }
    
    data = []
    
    # 90 days, 24 hours = 2160 slots per zone. We'll sample from these.
    start_date = datetime.datetime(2023, 1, 1)
    
    for _ in range(num_samples):
        zone_id = np.random.choice(zones)
        days_offset = np.random.randint(0, 90)
        hour = np.random.randint(0, 24)
        
        timestamp = start_date + datetime.timedelta(days=days_offset, hours=hour)
        is_weekend = timestamp.weekday() >= 5
        
        # Base demand rate
        lam = 2.0
        
        # Peak hours
        if (7 <= hour <= 9) or (17 <= hour <= 19):
            lam *= 2.5
        elif (0 <= hour <= 5):
            lam *= 0.3
            
        if is_weekend and (20 <= hour <= 23 or 0 <= hour <= 2):
            lam *= 2.0
            
        # Zone B has inherently higher demand
        if zone_id == "ZONE_B":
            lam *= 1.5
            
        incident_count = np.random.poisson(lam)
        hotspot_score = min(100, (incident_count / (lam + 1e-5)) * 50)
        
        record = {
            "zone_id": zone_id,
            "latitude": zone_coords[zone_id][0],
            "longitude": zone_coords[zone_id][1],
            "timestamp": timestamp.isoformat(),
            "time_period_hour": hour,
            "is_weekend": is_weekend,
            "incident_count": incident_count,
            "hotspot_score": hotspot_score,
            "data_source": "SYNTHETIC_DEMO_DATA"
        }
        data.append(record)
        
    df = pd.DataFrame(data)
    
    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    df.to_csv(out_path, index=False)
    print(f"Demand data generated: {len(df)} records.")
    print(f"Saved to {out_path}")

if __name__ == "__main__":
    generate_demand_data()
