from __future__ import annotations

from pathlib import Path
from typing import Annotated

from fastapi import Body, FastAPI, HTTPException, Query

from models.disruption import DisruptionEvent
from tools.tool1_flight_schedule import FlightScheduleNotFoundError, get_flight_schedule
from tools.tool2_assigned_crew import AssignedCrewNotFoundError, get_assigned_crew
from tools.tool3_crew_available import get_available_crew
from tools.tool4_validate_constraints import validate_constraints
from tools.tool5_cost_calculator import calculate_cost
from tools.tool6_reassignment_generator import generate_reassignment_options
from utils.data_loader import load_json_file
from utils.time_utils import add_minutes


app = FastAPI(title="Crew Disruption Management Agent", version="0.1.0")


DATA_DIR = Path(__file__).resolve().parent / "data"


def _load_flight_record(flight_no: str) -> dict:
    flights = load_json_file(DATA_DIR / "flights.json")
    for item in flights:
        if item.get("flight_no") == flight_no:
            return item
    raise FlightScheduleNotFoundError(f"No normalized flight data found for flight: {flight_no}")


def _load_roster(flight_no: str) -> list[dict]:
    rosters = load_json_file(DATA_DIR / "rosters.json")
    roster = rosters.get(flight_no)
    if not isinstance(roster, list):
        raise AssignedCrewNotFoundError(f"No normalized roster found for flight: {flight_no}")
    return roster


def _load_airport_slot(origin: str, flight_no: str) -> dict:
    slots = load_json_file(DATA_DIR / "airport_slots.json")
    return slots.get(origin, {}).get(flight_no, {"max_additional_delay_minutes": 0, "slot_available": False})


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/flights/{flight_no}", responses={404: {"description": "Flight not found"}})
def flight_schedule(flight_no: str) -> dict:
    try:
        return get_flight_schedule(flight_no)
    except FlightScheduleNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/assigned-crew/{flight_no}", responses={404: {"description": "Assigned crew not found"}})
def assigned_crew(flight_no: str) -> dict:
    try:
        return get_assigned_crew(flight_no)
    except AssignedCrewNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/disruption/analyze", responses={404: {"description": "Flight or crew data not found"}})
def analyze_disruption(event: DisruptionEvent) -> dict[str, object]:
    try:
        get_flight_schedule(event.flight_no)
        crew = get_assigned_crew(event.flight_no)
        flight_record = _load_flight_record(event.flight_no)
        roster = _load_roster(event.flight_no)
    except (FlightScheduleNotFoundError, AssignedCrewNotFoundError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    delay_minutes = event.delay_hours * 60

    revised_schedule = {**flight_record}
    revised_schedule["new_departure"] = add_minutes(flight_record["original_departure"], delay_minutes)
    revised_schedule["new_arrival"] = add_minutes(flight_record["original_arrival"], delay_minutes)
    revised_schedule["delay_minutes"] = delay_minutes

    compliance = validate_constraints(roster, revised_schedule)

    roles = sorted({str(item.get("role")) for item in roster if item.get("role")})
    standby_candidates: dict[str, list[dict]] = {}
    for role in roles:
        standby_candidates[role] = get_available_crew(role=role, aircraft=revised_schedule["aircraft"], available_by=revised_schedule["new_departure"])

    options = generate_reassignment_options(
        violations=compliance,
        standbys=standby_candidates,
        costs={
            "crew_roster": roster,
            "airport_slot": _load_airport_slot(revised_schedule["origin"], event.flight_no),
        },
    )

    priced_options: list[dict] = []
    for option in options:
        cost = calculate_cost(
            {
                **option,
                "pax_count": revised_schedule.get("pax_count", 0),
                "original_delay_hours": event.delay_hours,
                "total_crew_count": len(roster),
                "origin": revised_schedule.get("origin", "SIN"),
            }
        )
        priced_options.append({**option, "cost": cost})

    compliant_options = [item for item in priced_options if item.get("compliance_status") == "FULLY_COMPLIANT"]
    recommended_option = None
    if compliant_options:
        recommended_option = min(compliant_options, key=lambda item: item.get("cost", {}).get("total_cost", 10**9))

    return {
        "message": "Milestone 5 workflow ready: disruption decision dashboard payload generated.",
        "input": event.model_dump(),
        "flight_schedule": revised_schedule,
        "assigned_crew": crew,
        "compliance": compliance,
        "standby_candidates": standby_candidates,
        "reassignment_options": priced_options,
        "recommended_option": recommended_option,
        "status": "READY_FOR_MILESTONE_5",
    }


@app.get("/standby/available")
def standby_available(
    role: Annotated[str, Query(..., min_length=2)],
    aircraft: Annotated[str, Query(..., min_length=2)],
    available_by: Annotated[str, Query(..., min_length=4)],
) -> dict:
    return {
        "role": role,
        "aircraft": aircraft,
        "available_by": available_by,
        "candidates": get_available_crew(role=role, aircraft=aircraft, available_by=available_by),
    }


@app.post("/crew/validate")
def crew_validate(body: Annotated[dict, Body(...)]) -> dict:
    crew = body.get("crew", [])
    flight = body.get("flight", {})
    return {
        "results": validate_constraints(crew=crew, flight=flight),
    }


@app.post("/cost/calculate")
def cost_calculate(body: Annotated[dict, Body(...)]) -> dict:
    return calculate_cost(body)


@app.post("/options/generate")
def options_generate(body: Annotated[dict, Body(...)]) -> dict:
    violations = body.get("violations", [])
    standbys = body.get("standbys", {})
    costs = body.get("costs", {})
    return {
        "options": generate_reassignment_options(violations=violations, standbys=standbys, costs=costs),
    }
