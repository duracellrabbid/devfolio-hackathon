# Crew Disruption Management Agent (Hackathon)

A hackathon prototype for airline crew disruption handling, with:
- FastAPI backend scaffold
- Streamlit frontend for quick demo interaction
- Mock-data driven tool modules

## Current Implementation Status

Implemented:
- FastAPI app with:
  - `GET /health`
  - `POST /disruption/analyze` (scaffold response)
- Tool 1: `get_flight_schedule(flight_no)`
- Tool 2: `get_assigned_crew(flight_no)`
- Streamlit frontend:
  - backend health check
  - disruption input form
  - request/response viewer

Pending:
- Tool 3 to Tool 6 business logic
- Full `/disruption/analyze` orchestration across all tools
- Final planner report generation integration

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
├── requirements.txt
├── hackathon-implementation-plan.md
├── tools/
├── models/
├── utils/
├── agent/
├── data/
│   ├── Crew Schedule SIN-BKK 1 week updated.json
│   └── Standby Crew SIN.json
└── frontend/
    └── streamlit_app.py
```

## Mock Data Used

Primary mock files currently used by Tool 1 and Tool 2:
- `data/Crew Schedule SIN-BKK 1 week updated.json`
- `data/Standby Crew SIN.json`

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

### 3. Run backend (FastAPI)

```powershell
uvicorn main:app --reload
```

Backend will be available at:
- API: `http://127.0.0.1:8000`
- Docs: `http://127.0.0.1:8000/docs`

### 4. Run frontend (Streamlit)

Open a second terminal (with venv activated), then run:

```powershell
streamlit run frontend/streamlit_app.py
```

Streamlit app will open in your browser and call the backend URL configured in the sidebar.

## Quick Smoke Check

1. Start backend and frontend.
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

## Notes

- This is a hackathon-speed implementation.
- Automated tests are currently optional and not required for this phase.
- The current `/disruption/analyze` endpoint returns a scaffold response until full tool orchestration is completed.
