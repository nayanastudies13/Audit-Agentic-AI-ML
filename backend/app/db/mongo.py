"""MongoDB connection (one shared, thread-safe client for the whole app)."""
from __future__ import annotations

import logging
from threading import Lock
from typing import Optional

from gridfs import GridFSBucket
from pymongo import MongoClient
from pymongo.database import Database

from backend.app.core.config import MONGODB_DB_NAME, MONGODB_TIMEOUT_MS, MONGODB_URI

logger = logging.getLogger(__name__)

_client: Optional[MongoClient] = None
_lock = Lock()


def get_client() -> MongoClient:
    global _client
    with _lock:
        if _client is None:
            _client = MongoClient(
                MONGODB_URI,
                serverSelectionTimeoutMS=MONGODB_TIMEOUT_MS,
                connectTimeoutMS=MONGODB_TIMEOUT_MS,
                socketTimeoutMS=MONGODB_TIMEOUT_MS,
                tz_aware=True,
                appname="audit-agentic-ai",
            )
        return _client


def get_db() -> Database:
    return get_client()[MONGODB_DB_NAME]


def get_gridfs_bucket() -> GridFSBucket:
    return GridFSBucket(get_db(), bucket_name="reports_fs")


def ping() -> bool:
    """Return True when MongoDB answers, False otherwise (never raises)."""
    try:
        get_client().admin.command("ping")
        return True
    except Exception as exc:  # noqa: BLE001
        logger.warning("MongoDB ping failed: %s", exc)
        return False


def close_client() -> None:
    global _client
    with _lock:
        if _client is not None:
            _client.close()
            _client = None