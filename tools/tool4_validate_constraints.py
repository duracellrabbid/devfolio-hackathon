from __future__ import annotations

from pathlib import Path

from utils.data_loader import load_json_file
from utils.route_utils import AIRPORT_TO_COUNTRY
from utils.time_utils import hhmm_to_minutes


CONSTRAINTS_PATH = Path(__file__).resolve().parents[1] / "data" / "constraints.json"
ROLE_REQUIREMENTS_PATH = Path(__file__).resolve().parents[1] / "data" / "flight_role_requirements.json"


def _minutes_until(reference: int, next_time: int) -> int:
    """Return forward minutes from reference time to next_time in a 24h window."""
    if next_time >= reference:
        return next_time - reference
    return (24 * 60 - reference) + next_time


def _check_duty_window(member: dict, projected_flight_end: int) -> tuple[list[str], int]:
    violations: list[str] = []
    max_duty_end = hhmm_to_minutes(member.get("max_duty_end", "00:00"))
    duty_buffer_minutes = max_duty_end - projected_flight_end
    if duty_buffer_minutes < 0:
        over = abs(duty_buffer_minutes)
        violations.append(f"Exceeds max duty time by {over // 60}h {over % 60}m")
    return violations, duty_buffer_minutes


def _check_rest(member: dict, departure_minutes: int, min_rest_hours: int) -> list[str]:
    violations: list[str] = []
    last_rest_end = hhmm_to_minutes(member.get("last_rest_end", "00:00"))
    rest_minutes = _minutes_until(last_rest_end, departure_minutes)
    if rest_minutes < (min_rest_hours * 60):
        shortfall = (min_rest_hours * 60) - rest_minutes
        violations.append(f"Insufficient rest by {shortfall // 60}h {shortfall % 60}m")
    return violations


def _check_flight_fit(member: dict, expected_roles: set[str], aircraft: str) -> list[str]:
    violations: list[str] = []
    role = str(member.get("role", ""))
    if expected_roles and role not in expected_roles:
        violations.append("Role not part of flight manifest")
    if aircraft and aircraft not in member.get("qualified_aircraft", []):
        violations.append(f"Not qualified for aircraft {aircraft}")
    return violations


def _check_route_and_base(member: dict, destination_country: str, origin_airport: str) -> list[str]:
    violations: list[str] = []
    if destination_country not in member.get("visa", []):
        violations.append(f"Missing visa for destination {destination_country}")
    if member.get("current_location") != origin_airport:
        violations.append("Crew location does not match flight origin")
    return violations


def validate_constraints(crew: list[dict], flight: dict) -> list[dict]:
    constraints = load_json_file(CONSTRAINTS_PATH)
    role_requirements = load_json_file(ROLE_REQUIREMENTS_PATH)

    min_rest_hours = int(constraints.get("min_rest_hours", 10))
    post_flight_buffer = int(constraints.get("post_flight_buffer_minutes", 0))

    departure = str(flight.get("new_departure") or flight.get("original_departure") or flight.get("departure"))
    departure_minutes = hhmm_to_minutes(departure)
    flight_duration = int(flight.get("flight_duration_minutes", 0))
    projected_flight_end = departure_minutes + flight_duration + post_flight_buffer

    flight_no = str(flight.get("flight_no", ""))
    expected_roles = set(role_requirements.get(flight_no, {}).keys())

    destination_airport = str(flight.get("destination", "BKK"))
    destination_country = AIRPORT_TO_COUNTRY.get(destination_airport, "TH")
    origin_airport = str(flight.get("origin", "SIN"))
    aircraft = str(flight.get("aircraft", ""))

    results: list[dict] = []
    for member in crew:
        duty_violations, duty_buffer_minutes = _check_duty_window(member, projected_flight_end)
        rest_violations = _check_rest(member, departure_minutes, min_rest_hours)
        fit_violations = _check_flight_fit(member, expected_roles, aircraft)
        route_base_violations = _check_route_and_base(member, destination_country, origin_airport)
        violations = duty_violations + rest_violations + fit_violations + route_base_violations

        role = str(member.get("role", ""))

        eligible = len(violations) == 0
        if not eligible:
            risk_level = "HIGH"
        elif duty_buffer_minutes < 30:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        results.append(
            {
                "crew_id": member.get("crew_id"),
                "name": member.get("name"),
                "role": role,
                "eligible": eligible,
                "violations": violations,
                "risk_level": risk_level,
                "duty_buffer_minutes": duty_buffer_minutes,
            }
        )

    return results
