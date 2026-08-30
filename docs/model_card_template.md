# Model Cards

> [!WARNING]
> **PROTOTYPE DISCLAIMER**: These models are trained strictly on **SYNTHETIC_DEMO_DATA** for demonstration and prototype development. They are not intended for clinical use.

## Priority Classifier Model Card
- **Model Name**: SOTE Priority Classifier
- **Version**: 1.0.0-synthetic
- **Type**: Random Forest Classifier
- **Intended Use**: Dispatch priority support only, never sole decision maker.
- **Out-of-Scope Uses**: Real clinical diagnosis, automated dispatch without human-in-the-loop.
- **Training Data**: SYNTHETIC_DEMO_DATA (not real EMS data).
- **Features**: `severity`, `emergency_type`, `patient_age`, `consciousness_status`.
- **Performance**: [fill from evaluation] - measured on synthetic data.
- **Limitations**: Does not understand complex medical narratives or corner cases.
- **Ethical Considerations**: Risk of bias based on inputted synthetic demographic mappings. Always requires human review.

## ETA Regressor Model Card
- **Model Name**: SOTE ETA Regressor
- **Version**: 1.0.0-synthetic
- **Type**: Gradient Boosting Regressor
- **Intended Use**: Approximating travel time for dispatch ranking.
- **Out-of-Scope Uses**: Real ambulance navigation, critical path planning.
- **Training Data**: SYNTHETIC_DEMO_DATA (not real EMS data).
- **Features**: `distance_km`, `traffic_level`, `time_of_day`.
- **Performance**: [fill from evaluation] - measured on synthetic data.
- **Limitations**: Based on straight-line mock routing and synthetic traffic patterns, not actual road networks.
- **Ethical Considerations**: Over-reliance on model ETA could result in delayed response if real-world traffic events (accidents, roadblocks) are ignored.
