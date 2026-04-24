from fastapi import FastAPI, HTTPException

from models.disruption import DisruptionEvent
from tools.tool1_flight_schedule import FlightScheduleNotFoundError, get_flight_schedule
from tools.tool2_assigned_crew import AssignedCrewNotFoundError, get_assigned_crew
from utils.time_utils import add_minutes


app = FastAPI(title="Crew Disruption Management Agent", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/flights/{flight_no}")
def flight_schedule(flight_no: str) -> dict:
    try:
        return get_flight_schedule(flight_no)
    except FlightScheduleNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/assigned-crew/{flight_no}")
def assigned_crew(flight_no: str) -> dict:
    try:
        return get_assigned_crew(flight_no)
    except AssignedCrewNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/disruption/analyze")
def analyze_disruption(event: DisruptionEvent) -> dict[str, object]:
    try:
        schedule = get_flight_schedule(event.flight_no)
        crew = get_assigned_crew(event.flight_no)
    except (FlightScheduleNotFoundError, AssignedCrewNotFoundError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    # Milestone 2 scope: fetch schedule and assigned crew, then apply disruption delay.
    delay_minutes = event.delay_hours * 60
    revised_schedule = {
        **schedule,
        "original_departure": schedule["departure"],
        "original_arrival": schedule["arrival"],
        "new_departure": add_minutes(schedule["departure"], delay_minutes),
        "new_arrival": add_minutes(schedule["arrival"], delay_minutes),
        "delay_minutes": delay_minutes,
    }

    return {
        "message": "Milestone 2 complete: schedule and assigned crew retrieved.",
        "input": event.model_dump(),
        "flight_schedule": revised_schedule,
        "assigned_crew": crew,
        "status": "READY_FOR_MILESTONE_3",
    }
