"""Pydantic models for the `lifecycle_events` collection."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

LifecycleEventType = Literal[
    "Purchased", "Ownership Transfer", "Refurbished", "Decommissioned", "Recycled"
]

LIFECYCLE_EVENT_TYPES: tuple[str, ...] = (
    "Purchased",
    "Ownership Transfer",
    "Refurbished",
    "Decommissioned",
    "Recycled",
)


class LifecycleEventCreate(BaseModel):
    product_id: str
    event_type: LifecycleEventType
    event_date: datetime
    location: str = Field(min_length=1, max_length=160)
    recorded_by: str = Field(min_length=1, max_length=160)
    notes: str = Field(min_length=1, max_length=1000)

    @field_validator("location", "recorded_by", "notes")
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("field must not be blank")
        return cleaned
