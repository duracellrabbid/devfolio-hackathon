from __future__ import annotations

import streamlit as st

from frontend.api_client import ApiClient


st.set_page_config(page_title="Crew Disruption Planner", layout="wide")

st.title("Crew Disruption Planner")
st.caption("Milestone 3 frontend scaffold: planner workflow over backend endpoints")

with st.sidebar:
    st.header("Backend Settings")
    backend_url = st.text_input("Backend URL", value="http://127.0.0.1:8000")

    st.header("Sample Event")
    st.markdown("Use `TR624` for the current mock schedule data.")

client = ApiClient(backend_url)

if "frontend_results" not in st.session_state:
    st.session_state.frontend_results = {}


col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Disruption Input")
    with st.form("disruption_form"):
        flight_no = st.text_input("Flight Number", value="TR624")
        delay_hours = st.number_input("Delay Hours", min_value=0, max_value=24, value=3, step=1)
        disruption_type = st.selectbox("Disruption Type", ["delay", "cancellation"], index=0)
        submitted = st.form_submit_button("Run Planner Flow")

with col2:
    st.subheader("Backend Health")
    if st.button("Check Health", use_container_width=True):
        ok, payload = client.health()
        if ok:
            msg = payload.get("status", "unknown")
            st.success(f"Backend status: {msg}")
        else:
            st.error(f"Health check failed: {payload.get('error', 'unknown error')}")


if submitted:
    payload = {
        "flight_no": flight_no.strip(),
        "delay_hours": int(delay_hours),
        "disruption_type": disruption_type,
    }

    with st.spinner("Calling backend endpoints..."):
        schedule_ok, schedule = client.flight_schedule(payload["flight_no"])
        crew_ok, crew = client.assigned_crew(payload["flight_no"])
        analyze_ok, analysis = client.analyze_disruption(payload)

    st.session_state.frontend_results = {
        "request_payload": payload,
        "schedule_ok": schedule_ok,
        "schedule": schedule,
        "crew_ok": crew_ok,
        "crew": crew,
        "analyze_ok": analyze_ok,
        "analysis": analysis,
    }

results = st.session_state.frontend_results

if results:
    st.subheader("Planner Results")
    tabs = st.tabs(["Request", "Flight Schedule", "Assigned Crew", "Disruption Analysis"])

    with tabs[0]:
        st.json(results["request_payload"])

    with tabs[1]:
        if results["schedule_ok"]:
            st.success("Flight schedule retrieved")
            st.json(results["schedule"])
        else:
            st.error("Flight schedule retrieval failed")
            st.json(results["schedule"])

    with tabs[2]:
        if results["crew_ok"]:
            st.success("Assigned crew retrieved")
            st.json(results["crew"])
        else:
            st.error("Assigned crew retrieval failed")
            st.json(results["crew"])

    with tabs[3]:
        if results["analyze_ok"]:
            st.success("Disruption analysis completed")
            st.json(results["analysis"])
        else:
            st.error("Disruption analysis failed")
            st.json(results["analysis"])

st.divider()
st.markdown("### Run Commands")
st.code("uvicorn main:app --reload", language="bash")
st.code("streamlit run frontend/streamlit_app.py", language="bash")
