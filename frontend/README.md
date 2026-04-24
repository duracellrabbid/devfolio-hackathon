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
- Disruption input form (flight, delay, disruption type)
- Calls backend endpoints:
	- `GET /flights/{flight_no}`
	- `GET /assigned-crew/{flight_no}`
	- `POST /disruption/analyze`
- Structured result tabs:
	- Request
	- Flight Schedule
	- Assigned Crew
	- Disruption Analysis

## Milestone 3 Status

Milestone 3 frontend scaffold is complete.
