"""API tests for the RepairLoop FastAPI + PyMongo backend."""

from app.seed import seed


def product_payload(serial_number: str = "SN-TEST-0001", **overrides) -> dict:
    payload = {
        "serial_number": serial_number,
        "brand": "TestBrand",
        "model": "TestModel",
        "category": "Laptop",
        "specifications": {
            "processor": "Test CPU",
            "ram": "8 GB",
            "storage": "256 GB SSD",
            "other": "Test device",
        },
        "purchase_date": "2024-01-10",
        "current_status": "Active",
    }
    payload.update(overrides)
    return payload


def repair_payload(product_id: str, **overrides) -> dict:
    payload = {
        "product_id": product_id,
        "repair_date": "2024-03-10",
        "service_center": "Campus Repair Lab",
        "technician_name": "Alex Kumar",
        "fault_description": "Battery drains quickly",
        "diagnosis": "Battery degradation",
        "parts_replaced": [
            {"part_name": "Battery Pack", "part_number": "BAT-1", "cost": 3200},
        ],
        "labor_cost": 800,
        "outcome": "Successful",
    }
    payload.update(overrides)
    return payload


def lifecycle_payload(product_id: str, **overrides) -> dict:
    payload = {
        "product_id": product_id,
        "event_type": "Purchased",
        "event_date": "2024-01-10T10:00:00Z",
        "location": "Central Depot",
        "recorded_by": "Admin",
        "notes": "Initial purchase",
    }
    payload.update(overrides)
    return payload


def create_product(client, serial: str = "SN-TEST-0001", **overrides) -> dict:
    response = client.post("/api/products", json=product_payload(serial, **overrides))
    assert response.status_code == 201, response.text
    return response.json()


# --------------------------------------------------------------------------- #
# Health & products CRUD
# --------------------------------------------------------------------------- #


def test_health_reports_database_connection(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["database"] == "connected"
    assert body["database_name"] == "repairloop_test"


def test_create_product_returns_serialized_document(client):
    product = create_product(client, "sn-test-0001")

    assert len(product["_id"]) == 24
    assert product["serial_number"] == "SN-TEST-0001"  # normalized to upper case
    assert product["purchase_date"] == "2024-01-10"
    assert product["created_at"].endswith("Z")
    assert product["specifications"]["processor"] == "Test CPU"


def test_duplicate_serial_number_is_rejected(client):
    create_product(client, "SN-DUP-0001")
    response = client.post("/api/products", json=product_payload("SN-DUP-0001"))

    assert response.status_code == 409
    assert "already registered" in response.json()["detail"]


def test_invalid_product_payload_returns_422(client):
    response = client.post(
        "/api/products", json=product_payload("SN-BAD-0001", current_status="Broken")
    )
    assert response.status_code == 422


def test_list_products_with_filters_and_search(client):
    create_product(client, "SN-LAP-0001", category="Laptop")
    create_product(client, "SN-MON-0001", category="Monitor", current_status="Recycled")

    all_products = client.get("/api/products").json()
    assert len(all_products) == 2

    laptops = client.get("/api/products", params={"category": "Laptop"}).json()
    assert [p["serial_number"] for p in laptops] == ["SN-LAP-0001"]

    recycled = client.get("/api/products", params={"status": "Recycled"}).json()
    assert [p["serial_number"] for p in recycled] == ["SN-MON-0001"]

    search = client.get("/api/products", params={"search": "mon"}).json()
    assert [p["serial_number"] for p in search] == ["SN-MON-0001"]


def test_get_product_by_id_and_serial(client):
    product = create_product(client, "SN-GET-0001")

    by_id = client.get(f"/api/products/{product['_id']}")
    by_serial = client.get("/api/products/serial/SN-GET-0001")

    assert by_id.status_code == 200
    assert by_serial.status_code == 200
    assert by_id.json()["_id"] == by_serial.json()["_id"] == product["_id"]


def test_get_product_errors(client):
    missing = client.get("/api/products/651a1b2c3d4e5f6a7b8c9d99")
    invalid = client.get("/api/products/not-an-object-id")
    missing_serial = client.get("/api/products/serial/SN-NOPE")

    assert missing.status_code == 404
    assert invalid.status_code == 400
    assert missing_serial.status_code == 404


def test_update_product_status_and_specifications(client):
    product = create_product(client, "SN-UPD-0001")

    response = client.put(
        f"/api/products/{product['_id']}",
        json={
            "current_status": "Under Repair",
            "specifications": {"processor": "New CPU", "ram": "16 GB"},
        },
    )

    assert response.status_code == 200
    updated = response.json()
    assert updated["current_status"] == "Under Repair"
    assert updated["specifications"]["processor"] == "New CPU"
    # Unspecified fields keep their previous values.
    assert updated["brand"] == "TestBrand"
    assert updated["purchase_date"] == "2024-01-10"


def test_delete_product_cascades_related_records(client):
    product = create_product(client, "SN-DEL-0001")
    client.post("/api/repairs", json=repair_payload(product["_id"]))
    client.post("/api/lifecycle", json=lifecycle_payload(product["_id"]))

    response = client.delete(f"/api/products/{product['_id']}")

    assert response.status_code == 200
    body = response.json()
    assert body["deleted_repairs"] == 1
    assert body["deleted_lifecycle_events"] == 1
    assert client.get(f"/api/products/{product['_id']}").status_code == 404
    assert client.get("/api/repairs").json() == []
    assert client.get("/api/lifecycle").json() == []


# --------------------------------------------------------------------------- #
# Repair events
# --------------------------------------------------------------------------- #


def test_create_repair_computes_total_cost_from_parts_and_labor(client):
    product = create_product(client, "SN-REP-0001")

    response = client.post(
        "/api/repairs",
        json=repair_payload(
            product["_id"],
            total_cost=1,  # must be ignored in favour of the server-side value
            parts_replaced=[
                {"part_name": "Battery Pack", "part_number": "BAT-1", "cost": 3200},
                {"part_name": "Gasket", "part_number": "GSK-1", "cost": 300},
            ],
            labor_cost=1500,
        ),
    )

    assert response.status_code == 201, response.text
    repair = response.json()
    assert repair["total_cost"] == 5000.0
    assert repair["labor_cost"] == 1500.0
    assert repair["product_id"] == product["_id"]
    assert repair["repair_date"] == "2024-03-10"
    assert len(repair["parts_replaced"]) == 2


def test_create_repair_requires_existing_product(client):
    response = client.post(
        "/api/repairs", json=repair_payload("651a1b2c3d4e5f6a7b8c9d99")
    )
    assert response.status_code == 404

    invalid = client.post("/api/repairs", json=repair_payload("not-an-id"))
    assert invalid.status_code == 400


def test_repair_listing_by_product_and_outcome(client):
    product = create_product(client, "SN-REP-0002")
    other = create_product(client, "SN-REP-0003")

    client.post("/api/repairs", json=repair_payload(product["_id"]))
    client.post(
        "/api/repairs",
        json=repair_payload(product["_id"], repair_date="2024-04-01", outcome="Partial"),
    )
    client.post("/api/repairs", json=repair_payload(other["_id"], outcome="Unrepairable"))

    by_product = client.get(f"/api/repairs/product/{product['_id']}").json()
    assert len(by_product) == 2
    # Newest first.
    assert [r["repair_date"] for r in by_product] == ["2024-04-01", "2024-03-10"]

    successful = client.get("/api/repairs", params={"outcome": "Successful"}).json()
    assert len(successful) == 1
    assert successful[0]["product_id"] == product["_id"]

    repair_id = by_product[0]["_id"]
    single = client.get(f"/api/repairs/{repair_id}")
    assert single.status_code == 200
    assert single.json()["_id"] == repair_id

    assert client.get("/api/repairs/product/not-an-id").status_code == 400


# --------------------------------------------------------------------------- #
# Lifecycle events
# --------------------------------------------------------------------------- #


def test_lifecycle_event_creation_and_chronological_history(client):
    product = create_product(client, "SN-LC-0001")

    client.post(
        "/api/lifecycle",
        json=lifecycle_payload(
            product["_id"], event_type="Purchased", event_date="2024-01-10T10:00:00Z"
        ),
    )
    client.post(
        "/api/lifecycle",
        json=lifecycle_payload(
            product["_id"],
            event_type="Refurbished",
            event_date="2024-05-10T10:00:00Z",
            notes="Refurbished and reissued",
        ),
    )

    history = client.get(f"/api/lifecycle/product/{product['_id']}").json()
    assert [event["event_type"] for event in history] == ["Purchased", "Refurbished"]

    events = client.get("/api/lifecycle", params={"event_type": "Refurbished"}).json()
    assert len(events) == 1
    assert events[0]["event_date"] == "2024-05-10T10:00:00Z"


def test_lifecycle_event_validation(client):
    product = create_product(client, "SN-LC-0002")

    bad_type = client.post(
        "/api/lifecycle",
        json=lifecycle_payload(product["_id"], event_type="Teleported"),
    )
    missing_product = client.post(
        "/api/lifecycle", json=lifecycle_payload("651a1b2c3d4e5f6a7b8c9d99")
    )

    assert bad_type.status_code == 422
    assert missing_product.status_code == 404


# --------------------------------------------------------------------------- #
# Analytics aggregations over the seeded dataset
# --------------------------------------------------------------------------- #


def test_analytics_pipelines_over_seeded_data(client):
    counts = seed(reset=True)
    assert counts == {"products": 10, "repair_events": 9, "lifecycle_events": 17}

    summary = client.get("/api/analytics/summary").json()
    assert summary["totalProducts"] == 10
    assert summary["totalRepairs"] == 9
    assert summary["totalLifecycleEvents"] == 17
    assert summary["totalExpenditure"] == 25100.0
    assert summary["reuseEvents"] == 8  # 3 Refurbished + 5 Ownership Transfer
    assert summary["recyclingEvents"] == 1

    statuses = client.get("/api/analytics/status-distribution").json()
    status_counts = {row["name"]: row["count"] for row in statuses}
    assert status_counts == {
        "Active": 4,
        "Refurbished": 2,
        "Under Repair": 2,
        "Decommissioned": 1,
        "Recycled": 1,
    }
    assert all(row["color"].startswith("#") for row in statuses)

    parts = client.get("/api/analytics/common-faulty-parts").json()
    assert len(parts) == 7
    assert parts[0]["component"] == '6.1" OLED Display Assembly'
    assert all(part["count"] == 1 for part in parts)

    costs = client.get("/api/analytics/repair-cost-by-category").json()
    assert costs[0] == {
        "category": "Laptop",
        "totalCost": 8000.0,
        "repairCount": 3,
        "averageCost": 2666.67,
    }

    trends = client.get("/api/analytics/repair-trends").json()
    assert [row["key"] for row in trends] == [
        "2023-11",
        "2023-12",
        "2024-01",
        "2024-02",
        "2024-03",
    ]
    assert trends[-1] == {
        "key": "2024-03",
        "month": "Mar 24",
        "totalRepairs": 2,
        "successfulRepairs": 1,
    }

    lifecycle = client.get("/api/analytics/lifecycle-distribution").json()
    lifecycle_counts = {row["name"]: row["count"] for row in lifecycle}
    assert lifecycle_counts["Purchased"] == 6
    assert lifecycle_counts["Ownership Transfer"] == 5
    assert lifecycle_counts["Refurbished"] == 3

    categories = client.get("/api/analytics/category-distribution").json()
    assert categories[0] == {"category": "Laptop", "count": 3}
    assert categories[1] == {"category": "Monitor", "count": 2}

    recent = client.get("/api/analytics/recent-repairs", params={"limit": 3}).json()
    assert len(recent) == 3
    assert recent[0]["repairDate"] == "2024-03-10"
    assert recent[0]["productModel"] == "ThinkClean EcoBook 14"
    assert recent[0]["ticketId"].startswith("REP-2024-")


def test_analytics_filters_by_category_year_and_since(client):
    seed(reset=True)

    laptops = client.get("/api/analytics/summary", params={"category": "Laptop"}).json()
    assert laptops["totalProducts"] == 3
    assert laptops["totalRepairs"] == 3
    assert laptops["totalExpenditure"] == 8000.0

    year_2024 = client.get("/api/analytics/summary", params={"year": 2024}).json()
    assert year_2024["totalRepairs"] == 7
    assert year_2024["totalProducts"] == 1  # purchased in 2024: only SN-LPT-2024-0088

    since = client.get(
        "/api/analytics/repair-trends", params={"since": "2024-02-01"}
    ).json()
    assert [row["key"] for row in since] == ["2024-02", "2024-03"]

    status_subset = client.get(
        "/api/analytics/status-distribution", params={"category": "Laptop"}
    ).json()
    assert {row["name"]: row["count"] for row in status_subset} == {
        "Active": 1,
        "Refurbished": 1,
        "Under Repair": 1,
    }


def test_analytics_endpoints_are_empty_but_valid_on_empty_database(client):
    assert client.get("/api/analytics/summary").json() == {
        "totalProducts": 0,
        "totalRepairs": 0,
        "totalLifecycleEvents": 0,
        "totalExpenditure": 0,
        "averageRepairCost": 0,
        "reuseEvents": 0,
        "recyclingEvents": 0,
    }
    assert client.get("/api/analytics/status-distribution").json() == []
    assert client.get("/api/analytics/common-faulty-parts").json() == []
    assert client.get("/api/analytics/repair-cost-by-category").json() == []
    assert client.get("/api/analytics/repair-trends").json() == []
    assert client.get("/api/analytics/recent-repairs").json() == []
