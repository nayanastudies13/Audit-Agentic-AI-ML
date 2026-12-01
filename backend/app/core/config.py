import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Load the project's .env file (GEMINI_API_KEY, MONGODB_URI, ...).
# Real environment variables (for example Azure "Application settings") always win over .env.
load_dotenv(PROJECT_ROOT / ".env")

UPLOAD_DIR = PROJECT_ROOT / "uploads"
REPORT_DIR = PROJECT_ROOT / "reports"

APP_NAME = os.getenv("APP_NAME", "Risk Assessment & Automated Audit Reporting System")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
API_PREFIX = os.getenv("API_PREFIX", "/api")
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "15"))
ALLOWED_EXTENSIONS = {".xlsx", ".xls"}
DEFAULT_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
]
CUSTOM_ORIGINS = os.getenv("CORS_ORIGINS", "")
if CUSTOM_ORIGINS:
    DEFAULT_ALLOWED_ORIGINS.extend(
        [origin.strip() for origin in CUSTOM_ORIGINS.split(",") if origin.strip()]
    )

# ---------------------------------------------------------------------------
# MongoDB
# ---------------------------------------------------------------------------
# Local MongoDB:  mongodb://localhost:27017
# Atlas:          mongodb+srv://<user>:<password>@<cluster>.mongodb.net/
# Azure DocumentDB / Cosmos DB for MongoDB: copy the connection string from the Azure portal.
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "audit_ai")
MONGODB_TIMEOUT_MS = int(os.getenv("MONGODB_TIMEOUT_MS", "5000"))
# An audit that is still "queued"/"processing" but has not been updated for this many
# minutes (for example because the server was restarted) is marked as failed on startup.
STALE_JOB_MINUTES = int(os.getenv("STALE_JOB_MINUTES", "15"))

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)
