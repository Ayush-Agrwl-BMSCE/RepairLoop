"""Business logic for the `repair_events` collection."""

from datetime import datetime, time, timezone
from typing import Any

from ..database import products_collection, repair_events_collection
from ..errors import InvalidReferenceError, NotFoundError
from ..models.repair_model import RepairCreate
from ..serializers import serialize_repair, to_object_id


def _repair_datetime(value) -> datetime:
    if isinstance(value, datetime):
        return value
    return datetime.combine(value, time.min, tzinfo=timezone.utc)


def list_repairs(
    product_id: str | None = None,
    outcome: str | None = None,
) -> list[dict[str, Any]]:
    query: dict[str, Any] = {}
    if product_id:
        object_id = to_object_id(product_id)
        if object_id is None:
            raise InvalidReferenceError(f"'{product_id}' is not a valid product id.")
        query["product_id"] = object_id
    if outcome:
        query["outcome"] = outcome

    cursor = repair_events_collection.find(query).sort(
        [("repair_date", -1), ("_id", -1)]
    )
    return [serialize_repair(document) for document in cursor]


def list_repairs_for_product(product_id: str) -> list[dict[str, Any]]:
    object_id = to_object_id(product_id)
    if object_id is None:
        raise InvalidReferenceError(f"'{product_id}' is not a valid product id.")
    if products_collection.count_documents({"_id": object_id}, limit=1) == 0:
        raise NotFoundError(f"No product found with id {product_id}.")

    cursor = repair_events_collection.find({"product_id": object_id}).sort(
        [("repair_date", -1)]
    )
    return [serialize_repair(document) for document in cursor]


def get_repair(repair_id: str) -> dict[str, Any]:
    object_id = to_object_id(repair_id)
    if object_id is None:
        raise InvalidReferenceError(f"'{repair_id}' is not a valid repair id.")
    document = repair_events_collection.find_one({"_id": object_id})
    if document is None:
        raise NotFoundError(f"No repair event found with id {repair_id}.")
    return serialize_repair(document)


def create_repair(payload: RepairCreate) -> dict[str, Any]:
    product_id = to_object_id(payload.product_id)
    if product_id is None:
        raise InvalidReferenceError(
            f"'{payload.product_id}' is not a valid product id."
        )
    if products_collection.count_documents({"_id": product_id}, limit=1) == 0:
        raise NotFoundError(f"No product found with id {payload.product_id}.")

    parts = [part.model_dump() for part in payload.parts_replaced]
    # total_cost is derived on the server so the stored values always agree.
    total_cost = float(payload.labor_cost) + sum(part["cost"] for part in parts)

    document = {
        "product_id": product_id,
        "repair_date": _repair_datetime(payload.repair_date),
        "service_center": payload.service_center,
        "technician_name": payload.technician_name,
        "fault_description": payload.fault_description,
        "diagnosis": payload.diagnosis,
        "parts_replaced": parts,
        "labor_cost": float(payload.labor_cost),
        "total_cost": total_cost,
        "outcome": payload.outcome,
    }
    result = repair_events_collection.insert_one(document)
    document["_id"] = result.inserted_id
    return serialize_repair(document)
