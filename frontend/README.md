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
- Disruption input form
- POST to `/disruption/analyze`
- Request/response preview for demo use
