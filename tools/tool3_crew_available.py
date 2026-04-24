from __future__ import annotations

from pathlib import Path

from utils.data_loader import load_json_file
from utils.route_utils import AIRPORT_TO_COUNTRY
from utils.time_utils import hhmm_to_minutes


STANDBY_PATH = Path(__file__).resolve().parents[1] / "data" / "standby_crew.json"
CONSTRAINTS_PATH = Path(__file__).resolve().parents[1] / "data" / "constraints.json"


def get_available_crew(role: str, aircraft: str, available_by: str) -> list[dict]:
    """Return top standby crew candidates for a role based on readiness and cost."""
    standby_pool = load_json_file(STANDBY_PATH)
    constraints = load_json_file(CONSTRAINTS_PATH)

    reporting_buffer = int(constraints.get("standby_reporting_buffer_minutes", 30))
    latest_ready_minute = hhmm_to_minutes(available_by) - reporting_buffer
    destination_country = AIRPORT_TO_COUNTRY.get("BKK", "TH")
    origin_airport = "SIN"

    candidates: list[dict] = []
    for standby in standby_pool:
        if standby.get("role") != role:
            continue
        if aircraft not in standby.get("qualified_aircraft", []):
            continue

        available_from = standby.get("available_from")
        if not isinstance(available_from, str):
            continue
        if hhmm_to_minutes(available_from) > latest_ready_minute:
            continue

        if destination_country not in standby.get("visa", []):
            continue
        if standby.get("current_location") != origin_airport:
            continue

        candidates.append(standby)

    candidates.sort(key=lambda item: (item.get("available_from", "99:99"), int(item.get("cost", 0))))
    return candidates[:3]
