from typing import Literal

from pydantic import BaseModel, Field


RiskLevel = Literal["HIGH", "MEDIUM", "LOW"]


class CrewMember(BaseModel):
    crew_id: str
    name: str
    role: str
    duty_start: str
    max_duty_end: str
    last_rest_end: str
    qualified_aircraft: list[str] = Field(default_factory=list)
    base: str
    current_location: str
    visa: list[str] = Field(default_factory=list)


class StandbyCrew(BaseModel):
    crew_id: str
    name: str
    role: str
    available_from: str
    qualified_aircraft: list[str] = Field(default_factory=list)
    base: str
    current_location: str
    visa: list[str] = Field(default_factory=list)
    cost: int = Field(ge=0)
    standby_type: Literal["AIRPORT_STANDBY", "HOME_STANDBY"]


class EligibilityResult(BaseModel):
    crew_id: str
    name: str
    role: str
    eligible: bool
    violations: list[str] = Field(default_factory=list)
    risk_level: RiskLevel
    duty_buffer_minutes: int
