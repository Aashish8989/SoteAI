# SOTE AI Architecture

> [!WARNING]
> **PROTOTYPE DISCLAIMER**: SOTE AI is a prototype designed for research and demonstration purposes only. It is **NOT** ready for production use. Trained strictly on **SYNTHETIC_DEMO_DATA**.

## Component Diagram
```text
+-------------------+       +-----------------------+
|  Frontend (HTML)  | <---> |  API Gateway (FastAPI)|
+-------------------+       +-----------+-----------+
                                        |
                            +-----------v-----------+
                            |     Service Layer     |
                            | (Dispatch, Ranking,   |
                            |  Fallback, Auth)      |
                            +----+-------------+----+
                                 |             |
                     +-----------v---+     +---v-----------+
                     |  AI Engine    |     |   Data Layer  |
                     | - Priority ML |     | - PostgreSQL /|
                     | - ETA ML      |     |   SQLite      |
                     +---------------+     +---------------+
```

## Layers

### 1. API Gateway
- Built with FastAPI.
- Handles incoming JSON validation via Pydantic.
- Authenticates using `X-API-Key`.
- Routes to corresponding Service layer functions.

### 2. Service Layer
- **Dispatch Orchestrator**: Manages the lifecycle of a dispatch request (Analyze -> Filter -> ETA -> Rank -> Explain).
- **Ranking Engine**: Applies normalized weighted scoring for ambulances.
- **Explanation Engine**: Generates human-readable rationales.
- **Fallback Logic**: Executes safely if ML models are unavailable (e.g., using Haversine distance).

### 3. AI Engine
- Scikit-learn or XGBoost based endpoints for inference.
- **Priority ML**: Classifies severity.
- **ETA ML**: Predicts travel times.
- Both fail gracefully back to the service layer.

### 4. Data Layer
- SQLAlchemy ORM.
- Tracks `Ambulance` state, `EmergencyRequest` history, and `DispatchEvent` logs.

## Data Flow
1. User submits an emergency via `POST /dispatch/recommend`.
2. Gateway authenticates the request.
3. Service Layer extracts features and calls **Priority ML**.
4. Service Layer filters unavailable/incompatible ambulances.
5. For each candidate, Service Layer calls **ETA ML**.
6. Candidates are passed to **Ranking Engine**.
7. Top candidate is selected; **Explanation Engine** generates rationale.
8. API returns the dispatch recommendation.

## Extensibility Points
- **Routing Engine**: Readily swap Haversine fallback with OSRM/Google Maps APIs.
- **Hospital Integration**: Extend ranking to consider destination hospitals.
- **Real-time WebSockets**: Push live ambulance location updates to the frontend.
