from __future__ import annotations

import requests
import streamlit as st


st.set_page_config(page_title="Crew Disruption Planner", layout="wide")

st.title("Crew Disruption Planner")
st.caption("Hackathon UI: Streamlit frontend for the crew disruption backend")

with st.sidebar:
    st.header("Backend Settings")
    backend_url = st.text_input("Backend URL", value="http://127.0.0.1:8000")

    st.header("Sample Event")
    st.markdown("Use TR624 for the current mock schedule data.")


def call_health(api_base: str) -> tuple[bool, str]:
    try:
        response = requests.get(f"{api_base}/health", timeout=5)
        response.raise_for_status()
        payload = response.json()
        return True, payload.get("status", "unknown")
    except Exception as exc:  # noqa: BLE001
        return False, str(exc)


def call_analyze(api_base: str, event_payload: dict) -> tuple[bool, dict]:
    try:
        response = requests.post(f"{api_base}/disruption/analyze", json=event_payload, timeout=20)
        response.raise_for_status()
        return True, response.json()
    except Exception as exc:  # noqa: BLE001
        return False, {"error": str(exc)}


col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Disruption Input")
    with st.form("disruption_form"):
        flight_no = st.text_input("Flight Number", value="TR624")
        delay_hours = st.number_input("Delay Hours", min_value=0, max_value=24, value=3, step=1)
        disruption_type = st.selectbox("Disruption Type", ["delay", "cancellation"], index=0)
        submitted = st.form_submit_button("Analyze Disruption")

with col2:
    st.subheader("Backend Health")
    if st.button("Check Health", use_container_width=True):
        ok, msg = call_health(backend_url)
        if ok:
            st.success(f"Backend status: {msg}")
        else:
            st.error(f"Health check failed: {msg}")


if submitted:
    payload = {
        "flight_no": flight_no.strip(),
        "delay_hours": int(delay_hours),
        "disruption_type": disruption_type,
    }

    st.subheader("Request Payload")
    st.json(payload)

    with st.spinner("Analyzing disruption..."):
        ok, result = call_analyze(backend_url, payload)

    st.subheader("Backend Response")
    if ok:
        st.success("Analysis completed")
        st.json(result)
    else:
        st.error("Analysis failed")
        st.json(result)

st.divider()
st.markdown("### Run Commands")
st.code("uvicorn main:app --reload", language="bash")
st.code("streamlit run frontend/streamlit_app.py", language="bash")
