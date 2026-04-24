from __future__ import annotations

import streamlit as st

from frontend.api_client import ApiClient


st.set_page_config(page_title="Crew Disruption Planner", layout="wide")

st.title("Disruption Operations Dashboard")
st.caption("Operator workflow: context -> compliance -> standby candidates -> options -> recommendation")

with st.sidebar:
    st.header("Backend Settings")
    backend_url = st.text_input("Backend URL", value="http://127.0.0.1:8000")

    st.header("Sample Event")
    st.markdown("Use `TR624` for the current mock schedule data.")

client = ApiClient(backend_url)

if "frontend_results" not in st.session_state:
    st.session_state.frontend_results = {}


def _fmt_minutes(minutes: int | None) -> str:
    if minutes is None:
        return "-"
    sign = "-" if minutes < 0 else ""
    value = abs(minutes)
    return f"{sign}{value} min"


def _fmt_currency(amount: int | float | None) -> str:
    if amount is None:
        return "SGD -"
    return f"SGD {int(amount):,}"


def _risk_rank(level: str) -> int:
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    return order.get(level, 99)


def _render_summary_band(analysis: dict) -> None:
    flight = analysis.get("flight_schedule", {})
    compliance = analysis.get("compliance", [])
    options = analysis.get("reassignment_options", [])

    high = sum(1 for row in compliance if row.get("risk_level") == "HIGH")
    medium = sum(1 for row in compliance if row.get("risk_level") == "MEDIUM")
    overall_risk = "LOW"
    if high:
        overall_risk = "HIGH"
    elif medium:
        overall_risk = "MEDIUM"

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Flight", flight.get("flight_no", "-"))
    k2.metric("Route", f"{flight.get('origin', '-')}-{flight.get('destination', '-')}")
    k3.metric("Delay", _fmt_minutes(flight.get("delay_minutes")))
    k4.metric("Overall Risk", overall_risk)
    k5.metric("Feasible Options", len(options))

    chips = [
        f"new dep {flight.get('new_departure', '-')}",
        f"new arr {flight.get('new_arrival', '-')}",
        f"aircraft {flight.get('aircraft', '-')}",
        f"pax {flight.get('pax_count', 0)}",
    ]
    st.markdown("".join([f"<span class='mono-chip'>{chip}</span>" for chip in chips]), unsafe_allow_html=True)


def _render_compliance(compliance: list[dict]) -> None:
    st.subheader("Compliance Overview")
    if not compliance:
        st.info("No compliance records available.")
        return

    high = sum(1 for row in compliance if row.get("risk_level") == "HIGH")
    medium = sum(1 for row in compliance if row.get("risk_level") == "MEDIUM")
    low = sum(1 for row in compliance if row.get("risk_level") == "LOW")

    c1, c2, c3 = st.columns(3)
    c1.metric("High Risk", high)
    c2.metric("Medium Risk", medium)
    c3.metric("Low Risk", low)

    sorted_rows = sorted(
        compliance,
        key=lambda row: (_risk_rank(str(row.get("risk_level"))), str(row.get("role", "")), str(row.get("crew_id", ""))),
    )

    for row in sorted_rows:
        with st.expander(
            f"{row.get('risk_level', 'UNKNOWN')} | {row.get('crew_id', '-')} | {row.get('role', '-')}",
            expanded=False,
        ):
            st.write(f"Name: {row.get('name', '-')}")
            st.write(f"Eligible: {row.get('eligible', False)}")
            st.write(f"Duty Buffer: {_fmt_minutes(row.get('duty_buffer_minutes'))}")
            violations = row.get("violations", [])
            if violations:
                for violation in violations:
                    st.warning(violation)
            else:
                st.success("No violations")


def _render_standby_candidates(candidates: dict[str, list[dict]]) -> None:
    st.subheader("Standby Candidates")
    if not candidates:
        st.info("No standby candidate data available.")
        return

    for role in sorted(candidates.keys()):
        role_candidates = sorted(
            candidates.get(role, []),
            key=lambda row: (str(row.get("available_from", "99:99")), int(row.get("cost", 0)), str(row.get("crew_id", ""))),
        )
        with st.expander(f"{role} ({len(role_candidates)} candidates)", expanded=False):
            if not role_candidates:
                st.warning("No available standby crew for this role.")
                continue
            table_rows = []
            for item in role_candidates:
                table_rows.append(
                    {
                        "Crew ID": item.get("crew_id"),
                        "Name": item.get("name"),
                        "Available From": item.get("available_from"),
                        "Standby Type": item.get("standby_type"),
                        "Cost": _fmt_currency(item.get("cost", 0)),
                        "Location": item.get("current_location"),
                    }
                )
            st.dataframe(table_rows, use_container_width=True, hide_index=True)


def _option_row(option: dict, inferred_risk: str) -> dict:
    return {
        "Option": f"#{option.get('option_id')} {option.get('label', '-')}",
        "Status": option.get("compliance_status", "-"),
        "Risk": inferred_risk,
        "Delay": _fmt_minutes(option.get("additional_delay_minutes", 0)),
        "Total Cost": _fmt_currency(option.get("cost", {}).get("total_cost", 0)),
        "Swaps": len(option.get("swaps", [])),
    }


def _render_options(options: list[dict], compliance: list[dict]) -> list[dict]:
    st.subheader("Reassignment Options")
    if not options:
        st.warning("No feasible options generated.")
        return []

    has_high = any(row.get("risk_level") == "HIGH" for row in compliance)
    has_medium = any(row.get("risk_level") == "MEDIUM" for row in compliance)
    baseline_risk = "LOW"
    if has_high:
        baseline_risk = "HIGH"
    elif has_medium:
        baseline_risk = "MEDIUM"

    ordered = sorted(
        options,
        key=lambda row: (
            0 if row.get("compliance_status") == "FULLY_COMPLIANT" else 1,
            int(row.get("cost", {}).get("total_cost", 10**9)),
            int(row.get("additional_delay_minutes", 10**9)),
            int(row.get("option_id", 10**9)),
        ),
    )

    rows = [_option_row(option, baseline_risk) for option in ordered]
    st.dataframe(rows, use_container_width=True, hide_index=True)

    for option in ordered:
        with st.expander(f"Option {option.get('option_id')}: {option.get('label', '-')}", expanded=False):
            left, right = st.columns(2)
            with left:
                st.write(f"Compliance: {option.get('compliance_status', '-')}")
                st.write(f"Additional Delay: {_fmt_minutes(option.get('additional_delay_minutes', 0))}")
                st.write(f"Swaps: {len(option.get('swaps', []))}")
            with right:
                st.write(f"Total Cost: {_fmt_currency(option.get('cost', {}).get('total_cost', 0))}")
                st.write(f"Currency: {option.get('cost', {}).get('currency', 'SGD')}")

            st.markdown("Swaps")
            swaps = option.get("swaps", [])
            if swaps:
                st.dataframe(swaps, use_container_width=True, hide_index=True)
            else:
                st.write("No crew swaps required.")

            retained = option.get("retained_crew", [])
            if retained:
                st.write("Retained Crew:")
                st.write(", ".join(sorted(retained)))

    return ordered


def _render_recommendation(recommended: dict | None, ordered_options: list[dict]) -> None:
    st.subheader("Suggested Best Option")

    chosen = recommended
    if not chosen and ordered_options:
        chosen = ordered_options[0]

    if not chosen:
        st.warning("No recommendation available.")
        return

    reason_bits = [
        f"status {chosen.get('compliance_status', '-')}",
        f"cost {_fmt_currency(chosen.get('cost', {}).get('total_cost', 0))}",
        f"extra delay {_fmt_minutes(chosen.get('additional_delay_minutes', 0))}",
    ]

    st.markdown(
        "<div class='recommend-card'>"
        f"<strong>Option {chosen.get('option_id')}: {chosen.get('label', '-')}</strong><br/>"
        f"Rationale: {' | '.join(reason_bits)}"
        "</div>",
        unsafe_allow_html=True,
    )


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

    if st.button("Clear Results", use_container_width=True):
        st.session_state.frontend_results = {}
        st.rerun()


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
    if not results["schedule_ok"]:
        st.error("Flight schedule retrieval failed")
        st.json(results["schedule"])
    if not results["crew_ok"]:
        st.error("Assigned crew retrieval failed")
        st.json(results["crew"])
    if not results["analyze_ok"]:
        st.error("Disruption analysis failed")
        st.json(results["analysis"])

    if results["analyze_ok"]:
        analysis = results["analysis"]
        st.success(analysis.get("message", "Disruption analysis completed"))

        _render_summary_band(analysis)
        _render_compliance(analysis.get("compliance", []))
        _render_standby_candidates(analysis.get("standby_candidates", {}))
        ordered_options = _render_options(
            analysis.get("reassignment_options", []),
            analysis.get("compliance", []),
        )
        _render_recommendation(analysis.get("recommended_option"), ordered_options)

        with st.expander("Raw Payloads", expanded=False):
            st.markdown("Request")
            st.json(results["request_payload"])
            st.markdown("Flight Schedule")
            st.json(results["schedule"])
            st.markdown("Assigned Crew")
            st.json(results["crew"])
            st.markdown("Analysis")
            st.json(results["analysis"])
else:
    st.info("Run a disruption scenario to populate the operations dashboard.")

st.divider()
st.markdown("### Run Commands")
st.code("uvicorn main:app --reload", language="bash")
st.code("streamlit run frontend/streamlit_app.py", language="bash")
