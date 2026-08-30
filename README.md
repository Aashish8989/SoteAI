# ⚕ SOTE AI: Emergency Transport Dispatch System

> [!WARNING]
> **PROTOTYPE DISCLAIMER**: SOTE AI is a prototype designed for research and demonstration purposes only. It is **NOT** ready for production use in real Emergency Medical Services (EMS). The system relies on **SYNTHETIC_DEMO_DATA** and should never be used as a sole decision-maker in real-world clinical or dispatch environments. All output metrics and claims are based solely on synthetic data evaluation.

## Table of Contents
- [Project Overview](#project-overview)
- [Problem Statement](#problem-statement)
- [Objectives](#objectives)
- [Architecture](#architecture)
- [AI Modules](#ai-modules)
- [Data Strategy](#data-strategy)
- [Folder Structure](#folder-structure)
- [Installation & Setup](#installation--setup)
- [Model Training](#model-training)
- [API Authentication](#api-authentication)
- [Example Usage](#example-usage)
- [Testing & Evaluation](#testing--evaluation)
- [Baseline Comparison](#baseline-comparison)
- [API Endpoints](#api-endpoints)
- [Limitations & Ethics](#limitations--ethics)

## Project Overview
SOTE AI is an AI-powered dispatch recommendation system aimed at optimizing emergency ambulance routing. By utilizing machine learning models to infer incident priority and estimate time of arrival (ETA), SOTE AI provides dispatchers with intelligent, ranked recommendations for ambulance deployment.

## Problem Statement
Emergency dispatchers face high cognitive load when trying to rapidly select the optimal ambulance for an incident. Variables such as ambulance capabilities, varying traffic conditions, and the severity of the emergency make manual optimization challenging.

## Objectives
1. Reduce dispatcher cognitive load by ranking available ambulances.
2. Estimate incident severity (Priority) using a trained classifier.
3. Predict ambulance ETA considering synthetic traffic and distance.
4. Support human-in-the-loop overrides for safety and accountability.
5. Provide interpretable explanations for all AI recommendations.
6. Gracefully fallback to heuristics (like Haversine distance) if models fail.

## Architecture
```text
[ Frontend UI ] <--> [ API Gateway / FastAPI ]
                            |
                     [ Service Layer ]
                     /       |       \
       [ Ranking ]  [ AI Engine ]  [ DB / SQLite ]
```
- **Frontend**: Web-based dispatcher interface.
- **API Gateway**: RESTful endpoints and authentication via FastAPI.
- **Service Layer**: Orchestrates requests, fallback logic, and explanations.
- **AI Engine**: Priority Classifier and ETA Regressor models.
- **Data Layer**: Stores ambulances, requests, and dispatch events.

## AI Modules
1. **Priority Classifier**: Categorizes emergencies (CRITICAL, HIGH, MEDIUM, LOW).
2. **ETA Regressor**: Estimates travel time based on distance and synthetic conditions.
3. **Ranking Engine**: Scores available candidates by combining ETA and capability matching.
4. **Explanation Engine**: Generates human-readable summaries of the AI's decision process.
5. **Fallback Logic**: Employs Haversine-based nearest-neighbor selection if models are offline.

## Data Strategy
All data used in this repository is **SYNTHETIC_DEMO_DATA**. We simulate Nairobi's geographic coordinates and synthetic traffic conditions. A future migration path for real EMS integration is documented, but current data is entirely fictitious.

## Folder Structure
```text
sote-ai/
├── backend/
│   ├── app/
│   │   ├── ai/
│   │   ├── api/
│   │   ├── db/
│   │   ├── services/
│   │   └── utils/
│   └── requirements.txt
├── docs/
│   ├── architecture.md
│   ├── ai_methodology.md
│   └── ...
├── tests/
│   ├── unit/
│   ├── integration/
│   └── regression/
├── frontend/
├── training/
└── README.md
```

## Installation & Setup
### Local Setup
```bash
git clone https://github.com/example/sote-ai.git
cd sote-ai
python -m venv venv
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate
pip install -r backend/requirements.txt
```

### Environment Configuration
```bash
cp .env.example .env
# Edit .env:
# SECRET_API_KEY=your_secret_key
# USE_SQLITE=true
```

### Start the Service
```bash
python -c "from backend.app.db.init_db import init_db; init_db()"
uvicorn backend.app.main:app --reload --port 8000
# Open frontend/index.html in a browser and connect to http://localhost:8000
```

### Docker
```bash
docker-compose up --build
```

## Model Training
```bash
pip install -r training/requirements.txt
python scripts/train_all_models.py
```

## API Authentication
All sensitive API endpoints require the `X-API-Key` header for authorization. Ensure your `.env` key matches the one provided in requests.

## Example Usage
**Example Request**
```bash
curl -X POST http://localhost:8000/dispatch/recommend \
  -H "X-API-Key: test-api-key-123" \
  -H "Content-Type: application/json" \
  -d '{
    "emergency_type": "CARDIAC",
    "severity": "CRITICAL",
    "latitude": -1.286389,
    "longitude": 36.817223,
    "patient_age": 45,
    "consciousness_status": "UNCONSCIOUS"
  }'
```

**Example Response**
```json
{
  "request_id": "req-uuid-1234",
  "ai_name": "SOTE AI",
  "priority": "CRITICAL",
  "selected_ambulance": "AMB-001",
  "explanation": "AMB-001 is nearest (3.2 km) and matches required capabilities.",
  "fallback_used": false,
  "dispatcher_action_required": true,
  "alternatives": [
    {
      "ambulance_id": "AMB-002",
      "eta_minutes": 8.5
    }
  ]
}
```

## Testing & Evaluation
```bash
pytest tests/ -v
pytest tests/unit/ -v
pytest tests/integration/ -v
```
To evaluate the models on the synthetic data:
```bash
python evaluation/run_evaluation.py
```

## Baseline Comparison
SOTE AI's recommendations are baselined against a simple "Nearest-Ambulance" heuristic (Haversine distance). All performance lifts are measured strictly on **SYNTHETIC_DEMO_DATA**.

## API Endpoints
| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Healthcheck (No auth) |
| GET | `/ready` | Readiness check |
| POST | `/emergency/analyze` | Returns priority inference |
| POST | `/dispatch/recommend` | Main dispatch endpoint |
| POST | `/dispatch/approve` | Approves a dispatch |
| POST | `/dispatch/override` | Overrides with manual choice |
| POST | `/eta/predict` | ETA estimation |

## Database Migration (PostgreSQL)
```bash
alembic upgrade head
alembic revision --autogenerate -m "description"
```

## Limitations & Ethics
- **Prototype Status**: Not a medical device.
- **Authority**: Final dispatch authority *must* remain with the human dispatcher. No auto-dispatch functionality is permitted.
- **Data Scope**: Trained on **SYNTHETIC_DEMO_DATA** only.

## Future Work
- Integration with real-time traffic APIs (e.g., Google Maps, Mapbox).
- Multi-incident optimization (fleet rebalancing).
- Hospital availability API integration.

## Troubleshooting
- **401 Unauthorized**: Check that `X-API-Key` is passed and matches `.env`.
- **422 Unprocessable Entity**: Validate JSON schema against payload.
- **Fallback Triggered**: Check if model weights are present in the `models/` directory.
