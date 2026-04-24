from __future__ import annotations

from math import ceil
from pathlib import Path

from utils.data_loader import load_json_file


COST_RULES_PATH = Path(__file__).resolve().parents[1] / "data" / "cost_rules.json"
STANDBY_PATH = Path(__file__).resolve().parents[1] / "data" / "standby_crew.json"


def calculate_cost(option: dict) -> dict:
    rules = load_json_file(COST_RULES_PATH)
    standby_pool = load_json_file(STANDBY_PATH)
    standby_by_id = {item.get("crew_id"): item for item in standby_pool}

    swaps = option.get("swaps", [])
    additional_delay_minutes = int(option.get("additional_delay_minutes", 0))
    original_delay_hours = int(option.get("original_delay_hours", 0))
    pax_count = int(option.get("pax_count", 0))
    total_crew_count = int(option.get("total_crew_count", len(swaps)))
    origin = option.get("origin", "SIN")

    standby_cost = 0
    transport_count = 0
    positioning_count = 0
    for swap in swaps:
        standby_member = standby_by_id.get(swap.get("in"), {})
        standby_cost += int(standby_member.get("cost", 0))

        if standby_member.get("current_location") != origin:
            transport_count += 1
        if standby_member.get("base") != origin:
            positioning_count += 1

    total_delay_minutes = (original_delay_hours * 60) + additional_delay_minutes
    delay_threshold_minutes = int(rules.get("delay_threshold_minutes", 60))
    meal_allowance = int(rules.get("meal_per_crew", 0)) * total_crew_count if total_delay_minutes > 240 else 0

    passenger_delay_cost = 0
    if total_delay_minutes > delay_threshold_minutes:
        passenger_delay_cost = int(rules.get("passenger_delay_cost_per_hour", 0)) * ceil(total_delay_minutes / 60) * pax_count

    additional_delay_cost = ceil(additional_delay_minutes / 60) * int(rules.get("additional_delay_cost_per_hour", 0))
    transport_cost = transport_count * int(rules.get("transport_cost_per_person", 0))
    crew_positioning_cost = positioning_count * int(rules.get("crew_positioning_cost_per_person", 0))

    hotel_cost = 0
    if additional_delay_minutes >= 360:
        hotel_cost = total_crew_count * int(rules.get("hotel_cost_per_person", 0))

    total_cost = (
        standby_cost
        + hotel_cost
        + transport_cost
        + meal_allowance
        + passenger_delay_cost
        + additional_delay_cost
        + crew_positioning_cost
    )

    return {
        "option_id": int(option.get("option_id", 0)),
        "standby_cost": standby_cost,
        "hotel_cost": hotel_cost,
        "transport_cost": transport_cost,
        "meal_allowance": meal_allowance,
        "passenger_delay_cost": passenger_delay_cost,
        "additional_delay_cost": additional_delay_cost,
        "crew_positioning_cost": crew_positioning_cost,
        "total_cost": total_cost,
        "currency": rules.get("currency", "SGD"),
    }
