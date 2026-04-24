from __future__ import annotations

AIRPORT_TO_COUNTRY = {
    "SIN": "SG",
    "BKK": "TH",
    "KUL": "MY",
    "CGK": "ID",
    "SYD": "AU",
}


def split_route(route: str) -> tuple[str, str]:
    parts = route.split("-")
    if len(parts) != 2:
        raise ValueError(f"Invalid route value: {route}")
    return parts[0], parts[1]


def destination_country_from_route(route: str) -> str:
    _, destination_airport = split_route(route)
    if destination_airport not in AIRPORT_TO_COUNTRY:
        raise ValueError(f"Unknown destination airport code: {destination_airport}")
    return AIRPORT_TO_COUNTRY[destination_airport]
