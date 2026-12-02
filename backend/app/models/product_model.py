"""Pydantic models for the `products` collection."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

ProductStatus = Literal[
    "Active", "Under Repair", "Refurbished", "Decommissioned", "Recycled"
]

PRODUCT_STATUSES: tuple[str, ...] = (
    "Active",
    "Under Repair",
    "Refurbished",
    "Decommissioned",
    "Recycled",
)


class ProductSpecifications(BaseModel):
    """Embedded specifications sub-document (free-form keys are preserved)."""

    model_config = ConfigDict(extra="allow")

    processor: str = "N/A"
    ram: str = "N/A"
    storage: str = "N/A"
    other: str = "Standard OEM specifications"


class ProductCreate(BaseModel):
    serial_number: str = Field(min_length=1, max_length=120)
    brand: str = Field(min_length=1, max_length=120)
    model: str = Field(min_length=1, max_length=120)
    category: str = Field(min_length=1, max_length=80)
    specifications: ProductSpecifications = Field(default_factory=ProductSpecifications)
    purchase_date: date
    current_status: ProductStatus = "Active"

    @field_validator("serial_number")
    @classmethod
    def normalize_serial(cls, value: str) -> str:
        cleaned = value.strip().upper()
        if not cleaned:
            raise ValueError("serial_number must not be blank")
        return cleaned

    @field_validator("brand", "model", "category")
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("field must not be blank")
        return cleaned


class ProductUpdate(BaseModel):
    serial_number: str | None = Field(default=None, min_length=1, max_length=120)
    brand: str | None = Field(default=None, min_length=1, max_length=120)
    model: str | None = Field(default=None, min_length=1, max_length=120)
    category: str | None = Field(default=None, min_length=1, max_length=80)
    specifications: ProductSpecifications | None = None
    purchase_date: date | None = None
    current_status: ProductStatus | None = None

    @field_validator("serial_number")
    @classmethod
    def normalize_serial(cls, value: str | None) -> str | None:
        return value.strip().upper() if value is not None else None
