from __future__ import annotations


def _build_swaps(
    replacements_needed: list[dict],
    standby_by_role: dict[str, list[dict]],
) -> tuple[bool, list[dict]]:
    used_standby_ids: set[str] = set()
    swaps: list[dict] = []

    for crew_member in replacements_needed:
        role = crew_member.get("role")
        candidates = standby_by_role.get(role, [])
        selected = None
        for candidate in candidates:
            candidate_id = candidate.get("crew_id")
            if candidate_id in used_standby_ids:
                continue
            selected = candidate
            break

        if selected is None:
            return False, []

        used_standby_ids.add(selected.get("crew_id"))
        swaps.append(
            {
                "out": crew_member.get("crew_id"),
                "in": selected.get("crew_id"),
                "role": role,
            }
        )

    return True, swaps


def generate_reassignment_options(violations: list, standbys: dict, costs: dict) -> list[dict]:
    options: list[dict] = []
    crew_roster = costs.get("crew_roster", [])
    airport_slot_info = costs.get("airport_slot", {})

    high_risk = [item for item in violations if item.get("risk_level") == "HIGH"]
    medium_risk = [item for item in violations if item.get("risk_level") == "MEDIUM"]
    all_crew = list(violations)

    option_specs = [
        (1, "Targeted Crew Swap", high_risk, 0),
        (2, "Expanded Swap", high_risk + medium_risk, 0),
        (3, "Full Crew Replacement", all_crew, 0),
    ]

    for option_id, label, replace_group, additional_delay in option_specs:
        feasible, swaps = _build_swaps(replace_group, standbys)
        if not feasible:
            continue

        replaced_ids = {swap.get("out") for swap in swaps}
        retained = [member.get("crew_id") for member in crew_roster if member.get("crew_id") not in replaced_ids]

        options.append(
            {
                "option_id": option_id,
                "label": label,
                "swaps": swaps,
                "retained_crew": retained,
                "additional_delay_minutes": additional_delay,
                "compliance_status": "FULLY_COMPLIANT",
                "cost": {},
            }
        )

    max_additional_delay = int(airport_slot_info.get("max_additional_delay_minutes", 0))
    slot_available = bool(airport_slot_info.get("slot_available", False))
    required_delay = max(0, abs(min((item.get("duty_buffer_minutes", 0) for item in high_risk), default=0)))

    if required_delay > 0 and required_delay <= 120 and slot_available and required_delay <= max_additional_delay:
        options.append(
            {
                "option_id": 4,
                "label": "Further Delay",
                "swaps": [],
                "retained_crew": [member.get("crew_id") for member in crew_roster],
                "additional_delay_minutes": required_delay,
                "compliance_status": "FULLY_COMPLIANT",
                "cost": {},
            }
        )

    options.sort(key=lambda item: item.get("option_id", 999))
    return options
