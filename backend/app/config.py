"""Environment configuration for the RepairLoop backend."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load backend/.env regardless of the directory uvicorn is started from.
load_dotenv(Path(__file__).resolve().parent.parent / ".env")
load_dotenv()


class Settings:
    """Runtime settings loaded from environment variables (`.env`)."""

    HOST: str = os.getenv("HOST", "127.0.0.1")
    PORT: int = int(os.getenv("PORT", "8000"))

    MONGODB_URI: str = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    DATABASE_NAME: str = os.getenv("DATABASE_NAME", "repairloop_db")

    # Comma-separated list of origins allowed to call the API.
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:5173")

    @property
    def allowed_origins(self) -> list[str]:
        origins = [origin.strip() for origin in self.FRONTEND_URL.split(",")]
        return [origin for origin in origins if origin]


settings = Settings()
