"""Helpers that convert BSON values into JSON-friendly Python values."""

from datetime import date, datetime, timezone
from typing import Any

from bson import ObjectId


def to_object_id(value: str | ObjectId) -> ObjectId | None:
    """Return an ObjectId, or None when the value is not a valid ObjectId string."""
    if isinstance(value, ObjectId):
        return value
    if isinstance(value, str) and ObjectId.is_valid(value):
        return ObjectId(value)
    return None


def oid_str(value: Any) -> Any:
    return str(value) if isinstance(value, ObjectId) else value


def iso_date(value: Any) -> str | None:
    """Format a BSON date as `YYYY-MM-DD` (used for purchase/repair dates)."""
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    return value


def iso_datetime(value: Any) -> str | None:
    """Format a BSON date as an ISO-8601 UTC timestamp with a trailing `Z`."""
    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    if isinstance(value, date):
        return f"{value.isoformat()}T00:00:00Z"
    return value


def serialize_product(document: dict[str, Any]) -> dict[str, Any]:
    return {
        "_id": oid_str(document.get("_id")),
        "serial_number": document.get("serial_number"),
        "brand": document.get("brand"),
        "model": document.get("model"),
        "category": document.get("category"),
        "specifications": document.get("specifications") or {},
        "purchase_date": iso_date(document.get("purchase_date")),
        "current_status": document.get("current_status"),
        "created_at": iso_datetime(document.get("created_at")),
    }


def serialize_repair(document: dict[str, Any]) -> dict[str, Any]:
    return {
        "_id": oid_str(document.get("_id")),
        "product_id": oid_str(document.get("product_id")),
        "repair_date": iso_date(document.get("repair_date")),
        "service_center": document.get("service_center"),
        "technician_name": document.get("technician_name"),
        "fault_description": document.get("fault_description"),
        "diagnosis": document.get("diagnosis"),
        "parts_replaced": [
            {
                "part_name": part.get("part_name"),
                "part_number": part.get("part_number"),
                "cost": float(part.get("cost") or 0),
            }
            for part in document.get("parts_replaced") or []
        ],
        "labor_cost": float(document.get("labor_cost") or 0),
        "total_cost": float(document.get("total_cost") or 0),
        "outcome": document.get("outcome"),
    }


def serialize_lifecycle_event(document: dict[str, Any]) -> dict[str, Any]:
    return {
        "_id": oid_str(document.get("_id")),
        "product_id": oid_str(document.get("product_id")),
        "event_type": document.get("event_type"),
        "event_date": iso_datetime(document.get("event_date")),
        "location": document.get("location"),
        "recorded_by": document.get("recorded_by"),
        "notes": document.get("notes"),
    }
