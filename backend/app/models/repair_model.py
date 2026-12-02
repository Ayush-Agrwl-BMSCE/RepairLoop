"""Pydantic models for the `repair_events` collection."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator

RepairOutcome = Literal["Successful", "Partial", "Unrepairable"]

REPAIR_OUTCOMES: tuple[str, ...] = ("Successful", "Partial", "Unrepairable")


class ReplacedPart(BaseModel):
    """Embedded sub-document describing one replaced component."""

    part_name: str = Field(min_length=1, max_length=160)
    part_number: str = Field(default="OEM-GENERIC", max_length=120)
    cost: float = Field(default=0, ge=0)

    @field_validator("part_name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("part_name must not be blank")
        return cleaned

    @field_validator("part_number")
    @classmethod
    def normalize_part_number(cls, value: str) -> str:
        cleaned = (value or "").strip()
        return cleaned or "OEM-GENERIC"


class RepairCreate(BaseModel):
    product_id: str
    repair_date: date
    service_center: str = Field(min_length=1, max_length=160)
    technician_name: str = Field(min_length=1, max_length=160)
    fault_description: str = Field(min_length=1, max_length=1000)
    diagnosis: str = Field(min_length=1, max_length=1000)
    parts_replaced: list[ReplacedPart] = Field(default_factory=list)
    labor_cost: float = Field(default=0, ge=0)
    outcome: RepairOutcome

    @field_validator("service_center", "technician_name", "fault_description", "diagnosis")
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("field must not be blank")
        return cleaned
