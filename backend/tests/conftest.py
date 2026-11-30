"""Pytest fixtures: run against a dedicated local MongoDB test database."""

import os

import pytest

# Must be set before the application modules import Settings.
os.environ["DATABASE_NAME"] = "repairloop_test"
os.environ.setdefault("MONGODB_URI", "mongodb://127.0.0.1:27017")

from fastapi.testclient import TestClient  # noqa: E402

from app.database import (  # noqa: E402
    create_indexes,
    lifecycle_events_collection,
    products_collection,
    repair_events_collection,
)
from app.main import app  # noqa: E402


@pytest.fixture()
def client():
    """FastAPI test client with a clean database for every test."""
    products_collection.delete_many({})
    repair_events_collection.delete_many({})
    lifecycle_events_collection.delete_many({})
    create_indexes()
    with TestClient(app) as test_client:
        yield test_client
