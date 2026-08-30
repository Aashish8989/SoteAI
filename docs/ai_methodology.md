# AI Methodology

> [!WARNING]
> **PROTOTYPE DISCLAIMER**: SOTE AI is a prototype. All models are trained on **SYNTHETIC_DEMO_DATA**. No performance results are claimed without measured evidence. All metrics labeled with data source.

## Priority Classification
- **Approach**: Multi-class classification (CRITICAL, HIGH, MEDIUM, LOW).
- **Features**: `emergency_type`, `severity`, `consciousness_status`, `is_bleeding`, `patient_age`.
- **Model Choice**: Random Forest Classifier or XGBoost to handle categorical/numerical mix efficiently with good explainability.
- **Training Strategy**: Stratified cross-validation on synthetic incident logs.

## ETA Regression
- **Approach**: Continuous variable regression (minutes).
- **Features**: `distance_km` (Haversine), `traffic_level` (Synthetic), `time_of_day_hour`, `day_of_week`, `weather`.
- **Model Choice**: Gradient Boosting Regressor.
- **Fallback Chain**: If ETA ML fails, the system falls back to `distance_km / assumed_speed`.

## Ranking Engine
- **Methodology**: Weighted sum normalization.
- Candidates receive normalized scores for ETA ($S_{eta}$) and Capability Match ($S_{cap}$).
- Final Score = $W_{eta} \times S_{eta} + W_{cap} \times S_{cap}$.
- Weights are defined in application settings.

## Explanation Engine
- Explanations are templated using the most dominant factors (e.g., lowest ETA, strict capability matches).
- Maps internal model feature weights or simple heuristic triggers to human-readable sentences.

## Fallback Logic
- Triggers when models are not loaded, throw an exception, or return out-of-bounds anomalies.
- Reverts to simple geospatial shortest-distance and predefined severity mappings.

## Evaluation Methodology
- Evaluated entirely on **SYNTHETIC_DEMO_DATA**.
- ETA is measured in MAE and RMSE. Priority is measured in Macro-F1.
- Dispatch performance is measured by Top-1 Selection Rate versus the Haversine baseline.
