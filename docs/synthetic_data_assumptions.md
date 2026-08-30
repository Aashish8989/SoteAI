# Synthetic Data Assumptions

> [!WARNING]
> **PROTOTYPE DISCLAIMER**: SOTE AI relies exclusively on synthetic data. "This data does not represent real EMS operations in any jurisdiction."

## Overview
Due to the sensitivity and privacy requirements of real EMS logs, this project employs synthetic data for all training, testing, and demonstration purposes.

## Priority Data Generation Rules
- Base severity is assigned randomly but weighted heavily toward LOW/MEDIUM.
- Cardiac and Trauma events are artificially up-sampled to CRITICAL to simulate triage protocols.
- Patient age is normally distributed with a mean of 45.

## ETA Data Generation Rules
- Base travel time is derived using Haversine distance.
- `ambulance_speed_kmh` is assumed at 60 km/h in city bounds, 80 km/h on highways.
- Traffic multipliers are applied: x1.0 (LOW), x1.5 (MODERATE), x2.5 (HIGH).
- Synthetic weather events apply flat penalty modifiers (+2 to +5 minutes).

## Demand Data Generation Rules
- Incidents are geographically clustered in simulated hot-spots (e.g., Nairobi CBD).
- Time-of-day distributions follow a bi-modal curve (morning/evening rush hour peaks).

## Known Limitations
- Fails to account for actual road topology, one-way streets, or traffic lights.
- Ignores socio-economic and demographic nuances in call volume.
- Does not reflect accurate clinical presentations or corner-case combinations of symptoms.

## Migrating to Real Data
To replace with real data:
1. Ensure full HIPAA/GDPR compliance and anonymization.
2. Provide a CSV with columns matching the [Data Dictionary](data_dictionary.md).
3. Retrain using `scripts/train_all_models.py`.

## Reproducibility
All generation scripts use a fixed random seed (`42`) for reproducibility.
