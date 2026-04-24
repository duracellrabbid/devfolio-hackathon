# Crew Disruption Management Agent (Hackathon)

A hackathon prototype for airline crew disruption handling, with:
- FastAPI backend scaffold
- Streamlit frontend for quick demo interaction
- Mock-data driven tool modules

## Current Implementation Status

Implemented:
- FastAPI app with:
  - `GET /health`
  - `GET /flights/{flight_no}`
  - `GET /assigned-crew/{flight_no}`
  - `GET /standby/available?role=...&aircraft=...&available_by=...`
  - `POST /crew/validate`
  - `POST /cost/calculate`
  - `POST /options/generate`
  - `POST /disruption/analyze` (full decisioning payload)
- Tool 1: `get_flight_schedule(flight_no)`
- Tool 2: `get_assigned_crew(flight_no)`
- Tool 3: `get_available_crew(role, aircraft, available_by)`
- Tool 4: `validate_constraints(crew, flight)`
- Tool 5: `calculate_cost(option)`
- Tool 6: `generate_reassignment_options(violations, standbys, costs)`
- Streamlit frontend:
  - backend health check
  - disruption input form
  - operations dashboard with summary band, compliance section, standby section, options comparison, and recommendation card
  - clear empty/error/loading states and deterministic ordering for records/options

Pending:
- Optional LLM narrative report formatting over computed options

## Tech Stack

- Python
- FastAPI
- Pydantic
- Streamlit
- Requests

## Project Structure

```text
.
├── main.py
├── run_dev.py
├── requirements.txt
├── hackathon-implementation-plan.md
├── tools/
├── models/
├── utils/
├── agent/
├── data/
│   ├── Crew Schedule SIN-BKK 1 week updated.json
│   ├── Standby Crew SIN.json
│   ├── flights.json
│   ├── rosters.json
│   ├── standby_crew.json
│   ├── constraints.json
│   ├── cost_rules.json
│   ├── airport_slots.json
│   └── flight_role_requirements.json
└── frontend/
│   ├── api_client.py
│   └── streamlit_app.py
```

## Mock Data Used

Primary mock files currently used by Tool 1 and Tool 2:
- `data/Crew Schedule SIN-BKK 1 week updated.json`
- `data/Standby Crew SIN.json`

Additional normalized files added in Milestone 2 (derived from existing mock data) for upcoming Tool 3 to Tool 6 implementation:
- `data/flights.json`
- `data/rosters.json`
- `data/standby_crew.json`
- `data/constraints.json`
- `data/cost_rules.json`
- `data/airport_slots.json`
- `data/flight_role_requirements.json`

### Missing JSON Gap (Resolved)

Based on project requirements, these files were previously missing for downstream tool implementation:
- flight-level normalized records
- per-flight roster records in target schema
- role-level standby records in target schema
- explicit constraints and cost-rule configuration files

These are now present under `data/` and can be consumed by Tool 3 to Tool 6.

## How To Run

### 1. Create and activate virtual environment

PowerShell (Windows):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Start backend and frontend together (recommended)

```powershell
python run_dev.py
```

This single command starts:
- Backend API on http://127.0.0.1:8000
- Streamlit UI on http://127.0.0.1:8501

Use Ctrl+C once to stop both services.

### 4. Alternative: run services separately

Run backend:

```powershell
uvicorn main:app --reload
```

Backend will be available at:
- API: `http://127.0.0.1:8000`
- Docs: `http://127.0.0.1:8000/docs`

Run frontend in a second terminal (with venv activated):

```powershell
streamlit run frontend/streamlit_app.py
```

Streamlit app will open in your browser and call the backend URL configured in the sidebar.

## Quick Smoke Check

1. Start services with `python run_dev.py`.
2. In Streamlit:
- Click "Check Health" and confirm backend status is `ok`.
- Submit a disruption event (example flight: `TR624`).
3. Confirm request and response payloads render in the UI.

## Example API Request

```http
POST /disruption/analyze
Content-Type: application/json

{
  "flight_no": "TR624",
  "delay_hours": 3,
  "disruption_type": "delay"
}
```

## API Endpoints (Current)

- `GET /health`
- `GET /flights/{flight_no}`
- `GET /assigned-crew/{flight_no}`
- `GET /standby/available?role=...&aircraft=...&available_by=...`
- `POST /crew/validate`
- `POST /cost/calculate`
- `POST /options/generate`
- `POST /disruption/analyze`

## Notes

- This is a hackathon-speed implementation.
- Automated tests are currently optional and not required for this phase.
- Milestone 2 is complete for Tool 1 and Tool 2 integration.
- Milestone 3 is complete for Streamlit frontend scaffolding.
- Milestone 4 is complete for Tool 3 to Tool 6 integration.
- Milestone 5 is complete for dashboard polish and recommendation-focused presentation.
- `/disruption/analyze` now returns disruption input, revised schedule, assigned crew, compliance results, standby candidates, reassignment options with cost, and a recommended option.
