"""MongoDB aggregation pipelines that power the dashboard and analytics pages."""

import calendar
from datetime import date, datetime, time, timezone
from typing import Any

from pymongo.collection import Collection

from ..database import (
    lifecycle_events_collection,
    products_collection,
    repair_events_collection,
)
from ..models.lifecycle_model import LIFECYCLE_EVENT_TYPES
from ..models.product_model import PRODUCT_STATUSES
from ..serializers import iso_date, oid_str

STATUS_COLORS: dict[str, str] = {
    "Active": "#2d6a4f",
    "Refurbished": "#40916c",
    "Under Repair": "#d97706",
    "Decommissioned": "#64748b",
    "Recycled": "#1b4332",
}

EVENT_COLORS: dict[str, str] = {
    "Purchased": "#0284c7",
    "Ownership Transfer": "#d97706",
    "Refurbished": "#16a34a",
    "Decommissioned": "#64748b",
    "Recycled": "#1b4332",
}

REUSE_EVENT_TYPES = ("Refurbished", "Ownership Transfer")
RECYCLING_EVENT_TYPES = ("Recycled",)


def _range_query(year: int | None, since: date | None) -> dict[str, Any] | None:
    """Build a BSON date range filter for a `$match` stage."""
    if year is not None:
        start = datetime(year, 1, 1, tzinfo=timezone.utc)
        end = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
        return {"$gte": start, "$lt": end}
    if since is not None:
        return {"$gte": datetime.combine(since, time.min, tzinfo=timezone.utc)}
    return None


def _product_pipeline(
    category: str | None, year: int | None, since: date | None, field: str
) -> list[dict[str, Any]]:
    stages: list[dict[str, Any]] = []
    match: dict[str, Any] = {}
    if category:
        match["category"] = category
    date_range = _range_query(year, since)
    if date_range and field:
        match[field] = date_range
    if match:
        stages.append({"$match": match})
    return stages


def _repair_pipeline(
    category: str | None, year: int | None, since: date | None
) -> list[dict[str, Any]]:
    stages: list[dict[str, Any]] = []
    if category:
        stages.extend(
            [
                {
                    "$lookup": {
                        "from": "products",
                        "localField": "product_id",
                        "foreignField": "_id",
                        "as": "product",
                    }
                },
                {"$unwind": "$product"},
                {"$match": {"product.category": category}},
            ]
        )
    date_range = _range_query(year, since)
    if date_range:
        stages.append({"$match": {"repair_date": date_range}})
    return stages


def _lifecycle_pipeline(
    category: str | None, year: int | None, since: date | None
) -> list[dict[str, Any]]:
    stages: list[dict[str, Any]] = []
    if category:
        stages.extend(
            [
                {
                    "$lookup": {
                        "from": "products",
                        "localField": "product_id",
                        "foreignField": "_id",
                        "as": "product",
                    }
                },
                {"$unwind": "$product"},
                {"$match": {"product.category": category}},
            ]
        )
    date_range = _range_query(year, since)
    if date_range:
        stages.append({"$match": {"event_date": date_range}})
    return stages


def _group_counts(
    collection: Collection, pipeline: list[dict[str, Any]], field: str
) -> dict[str, int]:
    rows = collection.aggregate(
        pipeline + [{"$group": {"_id": f"${field}", "count": {"$sum": 1}}}]
    )
    return {str(row["_id"]): row["count"] for row in rows}


def summary(
    category: str | None = None, year: int | None = None, since: date | None = None
) -> dict[str, Any]:
    product_match: dict[str, Any] = {}
    if category:
        product_match["category"] = category
    date_range = _range_query(year, since)
    if date_range:
        product_match["purchase_date"] = date_range

    total_products = products_collection.count_documents(product_match)

    repair_totals = list(
        repair_events_collection.aggregate(
            _repair_pipeline(category, year, since)
            + [
                {
                    "$group": {
                        "_id": None,
                        "totalRepairs": {"$sum": 1},
                        "totalExpenditure": {"$sum": "$total_cost"},
                    }
                }
            ]
        )
    )
    repairs = repair_totals[0] if repair_totals else {}
    total_repairs = int(repairs.get("totalRepairs", 0))
    total_expenditure = float(repairs.get("totalExpenditure", 0))

    lifecycle_counts = _group_counts(
        lifecycle_events_collection,
        _lifecycle_pipeline(category, year, since),
        "event_type",
    )
    reuse_events = sum(lifecycle_counts.get(t, 0) for t in REUSE_EVENT_TYPES)
    recycling_events = sum(lifecycle_counts.get(t, 0) for t in RECYCLING_EVENT_TYPES)

    return {
        "totalProducts": total_products,
        "totalRepairs": total_repairs,
        "totalLifecycleEvents": sum(lifecycle_counts.values()),
        "totalExpenditure": round(total_expenditure, 2),
        "averageRepairCost": round(total_expenditure / total_repairs, 2)
        if total_repairs
        else 0,
        "reuseEvents": reuse_events,
        "recyclingEvents": recycling_events,
    }


def status_distribution(category: str | None = None) -> list[dict[str, Any]]:
    pipeline = _product_pipeline(category, None, None, "") + [
        {"$group": {"_id": "$current_status", "count": {"$sum": 1}}}
    ]
    counts = {
        str(row["_id"]): row["count"] for row in products_collection.aggregate(pipeline)
    }
    return [
        {"name": status, "count": counts[status], "color": STATUS_COLORS[status]}
        for status in PRODUCT_STATUSES
        if counts.get(status)
    ]


def category_distribution(
    category: str | None = None, year: int | None = None, since: date | None = None
) -> list[dict[str, Any]]:
    pipeline = _product_pipeline(category, year, since, "purchase_date") + [
        {"$group": {"_id": "$category", "count": {"$sum": 1}}},
        {"$sort": {"count": -1, "_id": 1}},
    ]
    return [
        {"category": str(row["_id"] or "Other"), "count": row["count"]}
        for row in products_collection.aggregate(pipeline)
    ]


def repair_trends(
    category: str | None = None, year: int | None = None, since: date | None = None
) -> list[dict[str, Any]]:
    pipeline = _repair_pipeline(category, year, since) + [
        {
            "$group": {
                "_id": {
                    "year": {"$year": "$repair_date"},
                    "month": {"$month": "$repair_date"},
                },
                "totalRepairs": {"$sum": 1},
                "successfulRepairs": {
                    "$sum": {"$cond": [{"$eq": ["$outcome", "Successful"]}, 1, 0]}
                },
            }
        },
        {"$sort": {"_id.year": 1, "_id.month": 1}},
    ]

    trends = []
    for row in repair_events_collection.aggregate(pipeline):
        year_value = int(row["_id"]["year"])
        month_value = int(row["_id"]["month"])
        trends.append(
            {
                "key": f"{year_value:04d}-{month_value:02d}",
                "month": f"{calendar.month_abbr[month_value]} {str(year_value)[2:]}",
                "totalRepairs": row["totalRepairs"],
                "successfulRepairs": row["successfulRepairs"],
            }
        )
    return trends


def common_faulty_parts(
    category: str | None = None,
    year: int | None = None,
    since: date | None = None,
    limit: int = 7,
) -> list[dict[str, Any]]:
    pipeline = (
        _repair_pipeline(category, year, since)
        + [
            {"$unwind": "$parts_replaced"},
            {
                "$group": {
                    "_id": "$parts_replaced.part_name",
                    "count": {"$sum": 1},
                    "totalCost": {"$sum": "$parts_replaced.cost"},
                }
            },
            {"$sort": {"count": -1, "totalCost": -1}},
            {"$limit": max(1, limit)},
        ]
    )
    return [
        {
            "component": str(row["_id"]),
            "count": row["count"],
            "totalCost": round(float(row["totalCost"] or 0), 2),
        }
        for row in repair_events_collection.aggregate(pipeline)
    ]


def repair_cost_by_category(
    category: str | None = None, year: int | None = None, since: date | None = None
) -> list[dict[str, Any]]:
    pipeline = _repair_pipeline(category, year, since)
    # The $lookup+$unwind product stages are skipped without a category filter,
    # so add them explicitly when the pipeline is otherwise unfiltered.
    if not any("$lookup" in stage for stage in pipeline):
        pipeline = [
            {
                "$lookup": {
                    "from": "products",
                    "localField": "product_id",
                    "foreignField": "_id",
                    "as": "product",
                }
            },
            {"$unwind": "$product"},
        ] + pipeline

    pipeline += [
        {
            "$group": {
                "_id": "$product.category",
                "totalCost": {"$sum": "$total_cost"},
                "repairCount": {"$sum": 1},
            }
        },
        {"$sort": {"totalCost": -1}},
    ]

    return [
        {
            "category": str(row["_id"] or "Other"),
            "totalCost": round(float(row["totalCost"] or 0), 2),
            "repairCount": row["repairCount"],
            "averageCost": round(float(row["totalCost"] or 0) / row["repairCount"], 2)
            if row["repairCount"]
            else 0,
        }
        for row in repair_events_collection.aggregate(pipeline)
    ]


def lifecycle_distribution(
    category: str | None = None, year: int | None = None, since: date | None = None
) -> list[dict[str, Any]]:
    counts = _group_counts(
        lifecycle_events_collection,
        _lifecycle_pipeline(category, year, since),
        "event_type",
    )
    return [
        {"name": event_type, "count": counts[event_type], "color": EVENT_COLORS[event_type]}
        for event_type in LIFECYCLE_EVENT_TYPES
        if counts.get(event_type)
    ]


def recent_repairs(limit: int = 6) -> list[dict[str, Any]]:
    pipeline = [
        {
            "$lookup": {
                "from": "products",
                "localField": "product_id",
                "foreignField": "_id",
                "as": "product",
            }
        },
        {"$unwind": "$product"},
        {"$sort": {"repair_date": -1, "_id": -1}},
        {"$limit": max(1, limit)},
    ]

    rows = []
    for document in repair_events_collection.aggregate(pipeline):
        product = document["product"]
        repair_date = document.get("repair_date")
        year_value = repair_date.year if isinstance(repair_date, datetime) else None
        rows.append(
            {
                "ticketId": f"REP-{year_value}-{str(document['_id'])[-4:].upper()}",
                "productId": oid_str(product.get("_id")),
                "productModel": f"{product.get('brand', '')} {product.get('model', '')}".strip(),
                "serialNumber": product.get("serial_number"),
                "category": product.get("category"),
                "faultDescription": document.get("fault_description"),
                "repairDate": iso_date(repair_date),
                "repairCost": round(float(document.get("total_cost") or 0), 2),
                "outcome": document.get("outcome"),
            }
        )
    return rows
