# API Documentation

> [!WARNING]
> **PROTOTYPE DISCLAIMER**: Not for production EMS use. Synthetically evaluated.

## Authentication
All endpoints (except `/health` and `/ready`) require an API key in the header: `X-API-Key: <your-key>`.

## Endpoints

### 1. `GET /health`
Returns 200 OK. No authentication required.

### 2. `GET /ready`
Checks DB and Model connectivity.

### 3. `POST /emergency/analyze`
Extracts priority from emergency context.
**Request**: JSON containing incident details.
**Response**: `{ "priority_class": "CRITICAL", "confidence": 0.89 }`

### 4. `GET /ambulances`
Lists all fleet assets and availability.

### 5. `POST /dispatch/recommend`
**Description**: Main dispatch orchestrator.
**Request**:
```json
{
  "emergency_type": "TRAUMA",
  "severity": "CRITICAL",
  "latitude": -1.292,
  "longitude": 36.821,
  "patient_age": 30
}
```
**Response**:
```json
{
  "request_id": "uuid",
  "ai_name": "SOTE AI",
  "selected_ambulance": "AMB-01",
  "priority": "CRITICAL",
  "explanation": "Nearest unit with ALS capability.",
  "fallback_used": false,
  "dispatcher_action_required": true
}
```

### 6. `POST /dispatch/approve`
**Request**: `{ "request_id": "uuid" }`
Approves the SOTE AI recommendation.

### 7. `POST /dispatch/override`
**Request**: `{ "request_id": "uuid", "reason": "Unit 2 closer by radio", "selected_ambulance": "AMB-02" }`
Records dispatcher override.

### 8. `POST /eta/predict`
Calculates ETA given origin and destination coords.

### 9. `POST /explain`
Fetches detailed explanation for a given dispatch event.

### 10. `POST /demand/forecast`
(Experimental) Forecasts incident hot-spots.

### 11. `POST /fleet/reposition`
(Experimental) Recommends idle fleet movements.
