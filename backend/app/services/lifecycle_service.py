"""Business logic for the `lifecycle_events` collection."""

from datetime import datetime, timezone
from typing import Any

from ..database import lifecycle_events_collection, products_collection
from ..errors import InvalidReferenceError, NotFoundError
from ..models.lifecycle_model import LifecycleEventCreate
from ..serializers import serialize_lifecycle_event, to_object_id


def list_events(
    product_id: str | None = None,
    event_type: str | None = None,
) -> list[dict[str, Any]]:
    query: dict[str, Any] = {}
    if product_id:
        object_id = to_object_id(product_id)
        if object_id is None:
            raise InvalidReferenceError(f"'{product_id}' is not a valid product id.")
        query["product_id"] = object_id
    if event_type:
        query["event_type"] = event_type

    cursor = lifecycle_events_collection.find(query).sort(
        [("event_date", -1), ("_id", -1)]
    )
    return [serialize_lifecycle_event(document) for document in cursor]


def list_events_for_product(product_id: str) -> list[dict[str, Any]]:
    """Chronological (oldest first) lifecycle history for one product."""
    object_id = to_object_id(product_id)
    if object_id is None:
        raise InvalidReferenceError(f"'{product_id}' is not a valid product id.")
    if products_collection.count_documents({"_id": object_id}, limit=1) == 0:
        raise NotFoundError(f"No product found with id {product_id}.")

    cursor = lifecycle_events_collection.find({"product_id": object_id}).sort(
        [("event_date", 1)]
    )
    return [serialize_lifecycle_event(document) for document in cursor]


def create_event(payload: LifecycleEventCreate) -> dict[str, Any]:
    product_id = to_object_id(payload.product_id)
    if product_id is None:
        raise InvalidReferenceError(
            f"'{payload.product_id}' is not a valid product id."
        )
    if products_collection.count_documents({"_id": product_id}, limit=1) == 0:
        raise NotFoundError(f"No product found with id {payload.product_id}.")

    event_date = payload.event_date
    if event_date.tzinfo is None:
        event_date = event_date.replace(tzinfo=timezone.utc)

    document = {
        "product_id": product_id,
        "event_type": payload.event_type,
        "event_date": event_date,
        "location": payload.location,
        "recorded_by": payload.recorded_by,
        "notes": payload.notes,
    }
    result = lifecycle_events_collection.insert_one(document)
    document["_id"] = result.inserted_id
    return serialize_lifecycle_event(document)
