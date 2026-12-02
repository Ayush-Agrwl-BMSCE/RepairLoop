"""Lifecycle milestone endpoints (`/api/lifecycle`)."""

from typing import Any

from fastapi import APIRouter, Query, status

from ..models.lifecycle_model import LifecycleEventCreate
from ..services import lifecycle_service

router = APIRouter(prefix="/api/lifecycle", tags=["Lifecycle"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_event(payload: LifecycleEventCreate) -> dict[str, Any]:
    """Append a new milestone event to the `lifecycle_events` collection."""
    return lifecycle_service.create_event(payload)


@router.get("")
def list_events(
    product_id: str | None = Query(default=None),
    event_type: str | None = Query(default=None),
) -> list[dict[str, Any]]:
    """List lifecycle events, newest first."""
    return lifecycle_service.list_events(product_id=product_id, event_type=event_type)


@router.get("/product/{product_id}")
def list_events_for_product(product_id: str) -> list[dict[str, Any]]:
    """Fetch the chronological (oldest first) lifecycle history of a product."""
    return lifecycle_service.list_events_for_product(product_id)
