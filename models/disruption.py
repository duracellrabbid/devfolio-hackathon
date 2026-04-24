from typing import Literal

from pydantic import BaseModel, Field


DisruptionType = Literal["delay", "cancellation"]


class DisruptionEvent(BaseModel):
    flight_no: str = Field(min_length=2, max_length=10)
    delay_hours: int = Field(ge=0, le=24)
    disruption_type: DisruptionType


class FlightInfo(BaseModel):
    flight_no: str
    route: str
    origin: str
    destination: str
    original_departure: str
    new_departure: str
    original_arrival: str
    new_arrival: str
    flight_duration_minutes: int = Field(gt=0)
    aircraft: str
    pax_count: int = Field(ge=0)
