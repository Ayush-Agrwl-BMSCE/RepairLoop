"""Synchronous PyMongo connection, collection handles and index setup."""

from pymongo import ASCENDING, MongoClient
from pymongo.database import Database

from .config import settings

# One synchronous client per process (PyMongo clients are thread-safe and pooled).
client: MongoClient = MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=5000)
db: Database = client[settings.DATABASE_NAME]

products_collection = db["products"]
repair_events_collection = db["repair_events"]
lifecycle_events_collection = db["lifecycle_events"]

# Reference index on repair events is also used by the monthly-trend aggregation.
REPAIR_INDEXES = [
    ([("product_id", ASCENDING)], "idx_product_id"),
    ([("repair_date", ASCENDING)], "idx_repair_date"),
]

LIFECYCLE_INDEXES = [
    ([("product_id", ASCENDING)], "idx_product_id"),
    ([("event_date", ASCENDING)], "idx_event_date"),
    ([("event_type", ASCENDING)], "idx_event_type"),
]


def create_indexes() -> None:
    """Create the indexes described in the project README (idempotent)."""
    products_collection.create_index(
        [("serial_number", ASCENDING)], unique=True, name="uniq_serial_number"
    )
    products_collection.create_index(
        [("current_status", ASCENDING)], name="idx_current_status"
    )
    products_collection.create_index([("category", ASCENDING)], name="idx_category")
    repair_events_collection.create_index(REPAIR_INDEXES[0][0], name=REPAIR_INDEXES[0][1])
    repair_events_collection.create_index(REPAIR_INDEXES[1][0], name=REPAIR_INDEXES[1][1])
    lifecycle_events_collection.create_index(
        LIFECYCLE_INDEXES[0][0], name=LIFECYCLE_INDEXES[0][1]
    )
    lifecycle_events_collection.create_index(
        LIFECYCLE_INDEXES[1][0], name=LIFECYCLE_INDEXES[1][1]
    )
    lifecycle_events_collection.create_index(
        LIFECYCLE_INDEXES[2][0], name=LIFECYCLE_INDEXES[2][1]
    )


def ping() -> bool:
    """Return True when MongoDB answers a ping command."""
    try:
        client.admin.command("ping")
        return True
    except Exception:
        return False


def get_db() -> Database:
    """Expose the database for tooling and tests."""
    return db
