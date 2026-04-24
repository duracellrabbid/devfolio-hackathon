from __future__ import annotations

from pathlib import Path

from utils.data_loader import load_json_file


SCHEDULE_PATH = Path(__file__).resolve().parents[1] / "data" / "Crew Schedule SIN-BKK 1 week updated.json"
STANDBY_PATH = Path(__file__).resolve().parents[1] / "data" / "Standby Crew SIN.json"


class AssignedCrewNotFoundError(LookupError):
    pass


def get_assigned_crew(flight_no: str) -> dict:
    """Return assigned crew for a flight and attach standby context from SIN pool."""
    schedule_payload = load_json_file(SCHEDULE_PATH)
    standby_payload = load_json_file(STANDBY_PATH)

    for crew_team in schedule_payload.get("crew_teams", []):
        for assignment in crew_team.get("assignments", []):
            if flight_no in assignment.get("flights", []):
                composition = crew_team.get("composition", {})
                return {
                    "flight_no": flight_no,
                    "crew_id": crew_team.get("crew_id"),
                    "captain": composition.get("captain"),
                    "first_officer": composition.get("first_officer"),
                    "cabin_crew": composition.get("cabin_crew", []),
                    "duty_start": assignment.get("duty_start"),
                    "duty_end": assignment.get("duty_end"),
                    "standby_pool": standby_payload.get("standby_crews", []),
                }

    raise AssignedCrewNotFoundError(f"No assigned crew found for flight: {flight_no}")
