import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pymongo.errors import PyMongoError

from backend.app.api.audit import router as audit_router
from backend.app.api.findings import router as findings_router
from backend.app.api.health import router as health_router
from backend.app.api.reports import router as reports_router
from backend.app.core.config import (
    API_PREFIX,
    APP_NAME,
    APP_VERSION,
    DEFAULT_ALLOWED_ORIGINS,
    MONGODB_DB_NAME,
)
from backend.app.db import audit_store
from backend.app.db.mongo import close_client, ping

logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(_: FastAPI):
    try:
        if not ping():
            logger.error("MongoDB ping failed on startup. Check MONGODB_URI in Azure Environment Variables.")
        else:
            audit_store.ensure_indexes()
            interrupted = audit_store.fail_stale_audits()
            if interrupted:
                logger.warning("Marked %s interrupted audit(s) as failed.", interrupted)
            logger.info("Connected to MongoDB database '%s'.", MONGODB_DB_NAME)
    except Exception as exc:
        logger.exception("Startup database initialization error: %s", exc)
    yield
    close_client()


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="FastAPI layer around the existing Agentic AI retail audit engine (MongoDB storage).",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=DEFAULT_ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(PyMongoError)
async def mongo_error_handler(_: Request, exc: PyMongoError) -> JSONResponse:
    logger.error("MongoDB error: %s", exc)
    return JSONResponse(status_code=503, content={"detail": "Database is not available right now. Please try again."})


app.include_router(health_router, prefix=API_PREFIX)
app.include_router(audit_router, prefix=API_PREFIX)
app.include_router(findings_router, prefix=API_PREFIX)
app.include_router(reports_router, prefix=API_PREFIX)


@app.get("/")
async def root() -> dict:
    return {"message": "Risk Assessment Audit API is running."}