from typing import Literal

from pydantic import BaseModel, Field


ComplianceStatus = Literal["FULLY_COMPLIANT", "INFEASIBLE", "PARTIAL"]


class SwapAssignment(BaseModel):
    out: str
    in_: str = Field(alias="in")
    role: str

    model_config = {"populate_by_name": True}


class CostBreakdown(BaseModel):
    option_id: int
    standby_cost: int = Field(ge=0)
    hotel_cost: int = Field(ge=0)
    transport_cost: int = Field(ge=0)
    meal_allowance: int = Field(ge=0)
    passenger_delay_cost: int = Field(ge=0)
    additional_delay_cost: int = Field(ge=0)
    crew_positioning_cost: int = Field(ge=0)
    total_cost: int = Field(ge=0)
    currency: Literal["SGD"] = "SGD"


class ReassignmentOption(BaseModel):
    option_id: int
    label: str
    swaps: list[SwapAssignment] = Field(default_factory=list)
    retained_crew: list[str] = Field(default_factory=list)
    additional_delay_minutes: int = Field(ge=0)
    compliance_status: ComplianceStatus
    cost: CostBreakdown
