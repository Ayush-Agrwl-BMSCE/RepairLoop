"""Database analytics endpoints (`/api/analytics`), all backed by aggregation pipelines."""

from datetime import date
from typing import Any

from fastapi import APIRouter, Query

from ..services import analytics_service

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/summary")
def get_summary(
    category: str | None = None,
    year: int | None = Query(default=None, ge=1970, le=2999),
    since: date | None = None,
) -> dict[str, Any]:
    """KPI totals across products, repairs and lifecycle events."""
    return analytics_service.summary(category=category, year=year, since=since)


@router.get("/status-distribution")
def get_status_distribution(
    category: str | None = None,
) -> list[dict[str, Any]]:
    """Count devices per `current_status` ($group by current_status)."""
    return analytics_service.status_distribution(category=category)


@router.get("/category-distribution")
def get_category_distribution(
    category: str | None = None,
    year: int | None = Query(default=None, ge=1970, le=2999),
    since: date | None = None,
) -> list[dict[str, Any]]:
    """Count products per category ($group by category)."""
    return analytics_service.category_distribution(
        category=category, year=year, since=since
    )


@router.get("/repair-trends")
def get_repair_trends(
    category: str | None = None,
    year: int | None = Query(default=None, ge=1970, le=2999),
    since: date | None = None,
) -> list[dict[str, Any]]:
    """Monthly ticket volume and successful resolutions ($group by year/month)."""
    return analytics_service.repair_trends(category=category, year=year, since=since)


@router.get("/common-faulty-parts")
def get_common_faulty_parts(
    category: str | None = None,
    year: int | None = Query(default=None, ge=1970, le=2999),
    since: date | None = None,
    limit: int = Query(default=7, ge=1, le=50),
) -> list[dict[str, Any]]:
    """Most frequently replaced parts ($unwind + $group + $sort + $limit)."""
    return analytics_service.common_faulty_parts(
        category=category, year=year, since=since, limit=limit
    )


@router.get("/repair-cost-by-category")
def get_repair_cost_by_category(
    category: str | None = None,
    year: int | None = Query(default=None, ge=1970, le=2999),
    since: date | None = None,
) -> list[dict[str, Any]]:
    """Total and average repair spend by product category ($lookup + $group)."""
    return analytics_service.repair_cost_by_category(
        category=category, year=year, since=since
    )


@router.get("/lifecycle-distribution")
def get_lifecycle_distribution(
    category: str | None = None,
    year: int | None = Query(default=None, ge=1970, le=2999),
    since: date | None = None,
) -> list[dict[str, Any]]:
    """Counts per lifecycle event type ($group by event_type)."""
    return analytics_service.lifecycle_distribution(
        category=category, year=year, since=since
    )


@router.get("/recent-repairs")
def get_recent_repairs(
    limit: int = Query(default=6, ge=1, le=50),
) -> list[dict[str, Any]]:
    """Most recent repair tickets joined with their product ($lookup + $sort)."""
    return analytics_service.recent_repairs(limit=limit)
