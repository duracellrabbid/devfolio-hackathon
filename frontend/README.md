# Streamlit Frontend

This folder contains the hackathon frontend built with Streamlit.

## Run

1. Start backend API:

```bash
uvicorn main:app --reload
```

2. Start Streamlit UI:

```bash
streamlit run frontend/streamlit_app.py
```

## Current Features

- Backend health check button
- Clear Results control
- Disruption input form (flight, delay, disruption type)
- Calls backend endpoints:
	- `GET /flights/{flight_no}`
	- `GET /assigned-crew/{flight_no}`
	- `POST /disruption/analyze`
- Milestone 5 operations dashboard view:
	- Top summary band (flight, route, delay, risk, option count)
	- Compliance overview with risk buckets and crew detail
	- Standby candidates grouped by role
	- Reassignment options comparison table and expanded details
	- Suggested best option card with rationale
	- Raw payloads expander for traceability

## Milestone 3 Status

Milestone 3 frontend scaffold is complete.

## Milestone 4 Status

Milestone 4 integration is complete for frontend display of compliance and option/cost outputs.

## Milestone 5 Status

Milestone 5 dashboard polish is complete.
