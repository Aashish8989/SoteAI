# Data Dictionary

> [!WARNING]
> **PROTOTYPE DISCLAIMER**: SOTE AI uses **SYNTHETIC_DEMO_DATA** only.

## Priority Features

| Feature | Description | Type | Units | Range | Missing Value Behavior | Encoding | Notes |
|---------|-------------|------|-------|-------|----------------------|----------|-------|
| `emergency_type` | Broad category of the incident | Categorical | None | CARDIAC, TRAUMA, etc. | Fallback to 'UNKNOWN' | One-hot | |
| `severity` | Caller reported severity | Categorical | None | LOW to CRITICAL | Required | Ordinal | |
| `consciousness_status` | Status of patient | Categorical | None | ALERT, UNCONSCIOUS | Assumed 'ALERT' if missing | One-hot | |
| `is_bleeding` | Bleeding indicated | Boolean | None | True/False | Assumed False | Binary | |
| `patient_age` | Age of patient | Numeric | Years | 0-120 | Median imputation | None | |

## ETA Features

| Feature | Description | Type | Units | Range | Missing Value Behavior | Encoding | Notes |
|---------|-------------|------|-------|-------|----------------------|----------|-------|
| `distance_km` | Straight-line distance | Numeric | km | >0 | Required | None | Haversine |
| `traffic_level` | Synthetic traffic load | Categorical | None | LOW, MODERATE, HIGH | Imputed to MODERATE | Ordinal | |
| `time_of_day_hour`| Hour of the incident | Numeric | Hour | 0-23 | Current local time | Cyclical | |
| `ambulance_speed_kmh`| Asset max speed capability | Numeric | km/h | 50-120 | Fleet default (80) | None | |

## Target Labels
- `priority_class`: CRITICAL, HIGH, MEDIUM, LOW
- `actual_eta_minutes`: Continuous float
