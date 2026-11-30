"""Business logic for the `products` collection."""

import re
from datetime import datetime, time, timezone
from typing import Any

from pymongo.errors import DuplicateKeyError

from ..database import (
    lifecycle_events_collection,
    products_collection,
    repair_events_collection,
)
from ..errors import ConflictError, InvalidReferenceError, NotFoundError
from ..models.product_model import ProductCreate, ProductUpdate
from ..serializers import serialize_product, to_object_id


def _purchase_datetime(value) -> datetime:
    """Store purchase dates as BSON dates at midnight UTC."""
    if isinstance(value, datetime):
        return value
    return datetime.combine(value, time.min, tzinfo=timezone.utc)


def list_products(
    category: str | None = None,
    status: str | None = None,
    search: str | None = None,
) -> list[dict[str, Any]]:
    query: dict[str, Any] = {}
    if category:
        query["category"] = category
    if status:
        query["current_status"] = status
    if search:
        pattern = re.escape(search.strip())
        query["$or"] = [
            {"serial_number": {"$regex": pattern, "$options": "i"}},
            {"brand": {"$regex": pattern, "$options": "i"}},
            {"model": {"$regex": pattern, "$options": "i"}},
        ]

    cursor = products_collection.find(query).sort([("created_at", -1), ("_id", -1)])
    return [serialize_product(document) for document in cursor]


def _get_document_or_404(product_id: str) -> dict[str, Any]:
    object_id = to_object_id(product_id)
    if object_id is None:
        raise InvalidReferenceError(f"'{product_id}' is not a valid product id.")
    document = products_collection.find_one({"_id": object_id})
    if document is None:
        raise NotFoundError(f"No product found with id {product_id}.")
    return document


def get_product(product_id: str) -> dict[str, Any]:
    return serialize_product(_get_document_or_404(product_id))


def get_product_by_serial(serial_number: str) -> dict[str, Any]:
    document = products_collection.find_one(
        {"serial_number": serial_number.strip().upper()}
    )
    if document is None:
        raise NotFoundError(f"No product found with serial number {serial_number}.")
    return serialize_product(document)


def create_product(payload: ProductCreate) -> dict[str, Any]:
    document = {
        "serial_number": payload.serial_number,
        "brand": payload.brand,
        "model": payload.model,
        "category": payload.category,
        "specifications": payload.specifications.model_dump(),
        "purchase_date": _purchase_datetime(payload.purchase_date),
        "current_status": payload.current_status,
        "created_at": datetime.now(timezone.utc),
    }
    try:
        result = products_collection.insert_one(document)
    except DuplicateKeyError as exc:  # unique index on serial_number
        raise ConflictError(
            f"A product with serial number {payload.serial_number} is already registered."
        ) from exc

    document["_id"] = result.inserted_id
    return serialize_product(document)


def update_product(product_id: str, payload: ProductUpdate) -> dict[str, Any]:
    _get_document_or_404(product_id)

    updates: dict[str, Any] = {}
    for field in ("serial_number", "brand", "model", "category", "current_status"):
        value = getattr(payload, field)
        if value is not None:
            updates[field] = value
    if payload.purchase_date is not None:
        updates["purchase_date"] = _purchase_datetime(payload.purchase_date)
    if payload.specifications is not None:
        updates["specifications"] = payload.specifications.model_dump()

    if not updates:
        return get_product(product_id)

    try:
        products_collection.update_one(
            {"_id": to_object_id(product_id)}, {"$set": updates}
        )
    except DuplicateKeyError as exc:
        raise ConflictError(
            f"A product with serial number {updates.get('serial_number')} is already registered."
        ) from exc

    return get_product(product_id)


def delete_product(product_id: str) -> dict[str, Any]:
    document = _get_document_or_404(product_id)
    object_id = document["_id"]

    repairs = repair_events_collection.delete_many({"product_id": object_id})
    events = lifecycle_events_collection.delete_many({"product_id": object_id})
    products_collection.delete_one({"_id": object_id})

    return {
        "message": f"Product {document['serial_number']} deleted.",
        "deleted_product_id": str(object_id),
        "deleted_repairs": repairs.deleted_count,
        "deleted_lifecycle_events": events.deleted_count,
    }
