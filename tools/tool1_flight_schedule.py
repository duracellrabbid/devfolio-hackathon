from __future__ import annotations

from pathlib import Path

from utils.data_loader import load_json_file


DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "Crew Schedule SIN-BKK 1 week updated.json"


class FlightScheduleNotFoundError(LookupError):
    pass


def get_flight_schedule(flight_no: str) -> dict:
    """Return schedule details for a flight from the weekly crew schedule mock data."""
    payload = load_json_file(DATA_PATH)
    aircraft = payload.get("aircraft_type", "UNKNOWN")

    for crew_team in payload.get("crew_teams", []):
        for assignment in crew_team.get("assignments", []):
            if flight_no in assignment.get("flights", []):
                return {
                    "flight_no": flight_no,
                    "route": "SIN-BKK",
                    "origin": "SIN",
                    "destination": "BKK",
                    "day": assignment.get("day"),
                    "departure": assignment.get("duty_start"),
                    "arrival": assignment.get("duty_end"),
                    "aircraft": aircraft,
                }

    raise FlightScheduleNotFoundError(f"No schedule found for flight: {flight_no}")
