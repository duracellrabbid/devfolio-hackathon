from __future__ import annotations


def generate_planner_report(payload: dict) -> str:
    """Return a deterministic fallback report for Milestone 1 scaffolding."""
    flight_no = payload.get("flight_no", "UNKNOWN")
    delay_hours = payload.get("delay_hours", "?")
    return (
        f"DISRUPTION CASE: {flight_no}\n"
        f"Delay: +{delay_hours} hours\n"
        "Report generator scaffold is ready."
    )
