from __future__ import annotations


def hhmm_to_minutes(value: str) -> int:
    """Convert HH:MM to absolute minutes from midnight."""
    parts = value.split(":")
    if len(parts) != 2:
        raise ValueError(f"Invalid HH:MM value: {value}")

    hours, minutes = int(parts[0]), int(parts[1])
    if not (0 <= hours <= 23 and 0 <= minutes <= 59):
        raise ValueError(f"Invalid HH:MM value: {value}")

    return (hours * 60) + minutes


def minutes_to_hhmm(total_minutes: int) -> str:
    wrapped = total_minutes % (24 * 60)
    hours = wrapped // 60
    minutes = wrapped % 60
    return f"{hours:02d}:{minutes:02d}"


def add_minutes(hhmm: str, delta_minutes: int) -> str:
    return minutes_to_hhmm(hhmm_to_minutes(hhmm) + delta_minutes)
