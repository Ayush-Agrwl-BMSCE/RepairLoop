"""Repair event endpoints (`/api/repairs`)."""

from typing import Any

from fastapi import APIRouter, Query, status

from ..models.repair_model import RepairCreate
from ..services import repair_service

router = APIRouter(prefix="/api/repairs", tags=["Repairs"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_repair(payload: RepairCreate) -> dict[str, Any]:
    """Log a new repair event with embedded parts and server-computed total cost."""
    return repair_service.create_repair(payload)


@router.get("")
def list_repairs(
    product_id: str | None = Query(default=None),
    outcome: str | None = Query(default=None),
) -> list[dict[str, Any]]:
    """List repair events, newest first."""
    return repair_service.list_repairs(product_id=product_id, outcome=outcome)


@router.get("/product/{product_id}")
def list_repairs_for_product(product_id: str) -> list[dict[str, Any]]:
    """Fetch all repair records for a specific product."""
    return repair_service.list_repairs_for_product(product_id)


@router.get("/{repair_id}")
def get_repair(repair_id: str) -> dict[str, Any]:
    """Get full details of a specific repair event."""
    return repair_service.get_repair(repair_id)
