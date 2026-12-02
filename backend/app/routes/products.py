"""Product endpoints (`/api/products`)."""

from typing import Any

from fastapi import APIRouter, Query, status

from ..models.product_model import ProductCreate, ProductUpdate
from ..services import product_service

router = APIRouter(prefix="/api/products", tags=["Products"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreate) -> dict[str, Any]:
    """Register a new product in the `products` collection."""
    return product_service.create_product(payload)


@router.get("")
def list_products(
    category: str | None = Query(default=None, description="Filter by category"),
    status_filter: str | None = Query(
        default=None, alias="status", description="Filter by current_status"
    ),
    search: str | None = Query(
        default=None, description="Case-insensitive match on serial, brand or model"
    ),
) -> list[dict[str, Any]]:
    """Retrieve products, optionally filtered by category, status or search text."""
    return product_service.list_products(
        category=category, status=status_filter, search=search
    )


@router.get("/serial/{serial_number}")
def get_product_by_serial(serial_number: str) -> dict[str, Any]:
    """Fetch a single product using its unique serial number."""
    return product_service.get_product_by_serial(serial_number)


@router.get("/{product_id}")
def get_product(product_id: str) -> dict[str, Any]:
    """Fetch detailed information for a single product by its ObjectId."""
    return product_service.get_product(product_id)


@router.put("/{product_id}")
def update_product(product_id: str, payload: ProductUpdate) -> dict[str, Any]:
    """Update product information or its current status."""
    return product_service.update_product(product_id, payload)


@router.delete("/{product_id}")
def delete_product(product_id: str) -> dict[str, Any]:
    """Delete a product and its dependent repair/lifecycle records."""
    return product_service.delete_product(product_id)
