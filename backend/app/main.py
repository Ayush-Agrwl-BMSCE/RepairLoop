"""FastAPI application entry point for RepairLoop."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import settings
from .database import create_indexes, ping
from .errors import AppError
from .routes import analytics, lifecycle, products, repairs


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create MongoDB indexes on startup (idempotent)."""
    create_indexes()
    yield


app = FastAPI(
    title="RepairLoop API",
    description=(
        "REST API for the RepairLoop product repair, reuse and lifecycle management "
        "system. Backed exclusively by MongoDB through synchronous PyMongo operations "
        "and aggregation pipelines."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.get("/", tags=["Health"])
def root() -> dict[str, str]:
    return {"service": "RepairLoop API", "docs": "/docs"}


@app.get("/api/health", tags=["Health"])
def health() -> dict[str, object]:
    """Report API and MongoDB availability."""
    database_up = ping()
    return {
        "status": "ok" if database_up else "degraded",
        "database": "connected" if database_up else "unreachable",
        "database_name": settings.DATABASE_NAME,
    }


app.include_router(products.router)
app.include_router(repairs.router)
app.include_router(lifecycle.router)
app.include_router(analytics.router)
