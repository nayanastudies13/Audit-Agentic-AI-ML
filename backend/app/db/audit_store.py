"""All MongoDB reads/writes for audits live in this one file.

Collections (database name comes from MONGODB_DB_NAME):

  audits              one small document per audit run: status, progress, workflow steps,
                      summary/metadata, findings, risk data, narrative, validation, ...
  audit_transactions  one document per transaction row ({audit_id, row_index, data}).
                      Kept separate because one audit has ~10,000 rows x ~170 columns
                      (tens of MB) and a single MongoDB document is limited to 16 MB.
  audit_reports       the generated Word report (.docx), stored via GridFS (chunked to
                      stay under Cosmos DB's per-document/per-request size limits).
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Iterable, List, Optional, Tuple

from pymongo import ASCENDING, DESCENDING

from backend.app.core.config import STALE_JOB_MINUTES
from backend.app.db.mongo import get_db, get_gridfs_bucket

logger = logging.getLogger(__name__)

AUDITS = "audits"
TRANSACTIONS = "audit_transactions"
REPORTS = "audit_reports"

_LIST_FIELDS = {
    "_id": 0,
    "audit_id": 1,
    "status": 1,
    "progress": 1,
    "dataset_name": 1,
    "created_at": 1,
    "updated_at": 1,
    "summary": 1,
    "metadata": 1,
    "report_path": 1,
    "transaction_count": 1,
    "error": 1,
}


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


# --------------------------------------------------------------------------- setup
def ensure_indexes() -> None:
    db = get_db()
    db[AUDITS].create_index([("audit_id", ASCENDING)], unique=True, name="audit_id_unique")
    db[AUDITS].create_index([("created_at", DESCENDING)], name="created_at_desc")
    db[TRANSACTIONS].create_index(
        [("audit_id", ASCENDING), ("row_index", ASCENDING)], name="audit_id_row_index"
    )
    db["reports_fs.files"].create_index([("metadata.audit_id", ASCENDING)], name="audit_id_idx")


# --------------------------------------------------------------------------- audits
def create_audit(doc: Dict[str, Any]) -> None:
    get_db()[AUDITS].insert_one(dict(doc))  # copy: insert_one adds "_id" to what it receives


def update_audit(audit_id: str, fields: Dict[str, Any]) -> None:
    get_db()[AUDITS].update_one({"audit_id": audit_id}, {"$set": fields})


def get_audit(audit_id: str) -> Optional[Dict[str, Any]]:
    return get_db()[AUDITS].find_one({"audit_id": audit_id}, {"_id": 0})


def list_audits(limit: int = 50, skip: int = 0) -> Tuple[List[Dict[str, Any]], int]:
    db = get_db()
    audit_collection = db[AUDITS]
    cursor = (
        audit_collection.find({}, _LIST_FIELDS)
        .sort("created_at", DESCENDING)
        .skip(skip)
        .limit(limit)
    )
    audits = list(cursor)
    total = audit_collection.count_documents({})
    audit_ids = [audit["audit_id"] for audit in audits if audit.get("audit_id")]
    report_ids = {
        doc["metadata"]["audit_id"]
        for doc in db["reports_fs.files"].find(
            {"metadata.audit_id": {"$in": audit_ids}},
            {"_id": 0, "metadata.audit_id": 1},
        )
    }

    for audit in audits:
        created_at = audit.get("created_at")
        if isinstance(created_at, datetime):
            if created_at.tzinfo is None:
                created_at = created_at.replace(tzinfo=timezone.utc)
            audit["created_at"] = created_at.isoformat()
        audit["summary"] = audit.get("summary") or audit.get("metadata") or {}
        audit["transaction_count"] = audit.get("transaction_count")
        if audit["transaction_count"] is None:
            audit["transaction_count"] = db[TRANSACTIONS].count_documents(
                {"audit_id": audit.get("audit_id")}
            )
        audit["report_available"] = audit.get("audit_id") in report_ids

    return audits, total


def delete_audit(audit_id: str) -> bool:
    db = get_db()
    db[TRANSACTIONS].delete_many({"audit_id": audit_id})
    bucket = get_gridfs_bucket()
    for file_doc in db["reports_fs.files"].find({"metadata.audit_id": audit_id}, {"_id": 1}):
        bucket.delete(file_doc["_id"])
    return db[AUDITS].delete_one({"audit_id": audit_id}).deleted_count > 0


def fail_stale_audits() -> int:
    """Mark audits that were interrupted (server restart/crash) as failed. Returns how many."""
    col = get_db()[AUDITS]
    cutoff = (datetime.now(timezone.utc) - timedelta(minutes=STALE_JOB_MINUTES)).isoformat()
    stale = list(col.find({"status": {"$in": ["queued", "processing"]}, "updated_at": {"$lt": cutoff}}))
    for doc in stale:
        workflow = doc.get("workflow") or []
        for step in workflow:
            if step.get("status") in {"pending", "in_progress"}:
                step["status"] = "failed"
        col.update_one(
            {"audit_id": doc["audit_id"]},
            {
                "$set": {
                    "status": "failed",
                    "progress": 100,
                    "workflow": workflow,
                    "error": "The audit was interrupted because the server restarted. Please run it again.",
                    "updated_at": _now_iso(),
                }
            },
        )
    return len(stale)


# --------------------------------------------------------------------------- transactions
def _safe_keys(row: Dict[str, Any]) -> Dict[str, Any]:
    """MongoDB-compatible services dislike '.' or a leading '$' in field names; fix only if needed."""
    if all(isinstance(k, str) and "." not in k and not k.startswith("$") for k in row):
        return row
    fixed: Dict[str, Any] = {}
    for key, value in row.items():
        name = str(key).replace(".", "_").lstrip("$") or "field"
        fixed[name] = value
    return fixed


import time
from pymongo.errors import BulkWriteError


def _insert_with_retry(col, batch: List[Dict[str, Any]], max_retries: int = 8) -> None:
    """insert_many with retry on Cosmos DB 16500 (rate limit) errors."""
    remaining = batch
    for attempt in range(max_retries):
        try:
            col.insert_many(remaining, ordered=False)
            return
        except BulkWriteError as bwe:
            write_errors = bwe.details.get("writeErrors", [])
            throttled = [e for e in write_errors if e.get("code") == 16500]
            other = [e for e in write_errors if e.get("code") != 16500]

            if other:
                # A real (non-throttling) error occurred — don't silently retry forever.
                logger.error("Non-throttling insert error(s): %s", other[:3])
                raise

            if not throttled:
                return  # nothing failed

            # Figure out which documents actually failed and need retrying.
            # Cosmos DB with ordered=False still processes all docs; failed indices
            # are given relative to the batch passed to insert_many.
            failed_indices = {e["index"] for e in throttled}
            remaining = [doc for i, doc in enumerate(remaining) if i in failed_indices]

            retry_after_ms = max((e.get("errInfo", {}) or {}).get("RetryAfterMs", 0) for e in throttled) if throttled else 0
            # Fall back to exponential backoff if the server didn't give a hint.
            delay = max(retry_after_ms / 1000.0, 0.5 * (2 ** attempt))
            logger.warning(
                "Cosmos DB throttled %d of %d inserts (attempt %d/%d); retrying in %.2fs",
                len(remaining), len(batch), attempt + 1, max_retries, delay,
            )
            time.sleep(delay)

    raise RuntimeError(f"Failed to insert {len(remaining)} documents after {max_retries} retries (persistent throttling)")


def save_transactions(audit_id: str, rows: Iterable[Dict[str, Any]], batch_size: int = 200) -> int:
    col = get_db()[TRANSACTIONS]
    col.delete_many({"audit_id": audit_id})  # makes a retry idempotent
    batch: List[Dict[str, Any]] = []
    count = 0
    for index, row in enumerate(rows):
        batch.append({"audit_id": audit_id, "row_index": index, "data": _safe_keys(row)})
        count += 1
        if len(batch) >= batch_size:
            _insert_with_retry(col, batch)
            batch = []
    if batch:
        _insert_with_retry(col, batch)
    return count

import time
from pymongo.errors import BulkWriteError


def get_transactions(audit_id: str, skip: int = 0, limit: Optional[int] = None) -> List[Dict[str, Any]]:
    cursor = (
        get_db()[TRANSACTIONS]
        .find({"audit_id": audit_id}, {"_id": 0, "data": 1})
        .sort("row_index", ASCENDING)
        .skip(skip)
    )
    if limit:
        cursor = cursor.limit(limit)
    return [doc["data"] for doc in cursor]


# --------------------------------------------------------------------------- reports
def save_report(audit_id: str, filename: str, content: bytes) -> None:
    db = get_db()
    bucket = get_gridfs_bucket()

    # Remove any previous report for this audit so a retry is idempotent.
    for existing in db["reports_fs.files"].find({"metadata.audit_id": audit_id}, {"_id": 1}):
        bucket.delete(existing["_id"])

    bucket.upload_from_stream(
        filename,
        content,
        metadata={
            "audit_id": audit_id,
            "size_bytes": len(content),
            "created_at": _now_iso(),
        },
    )


def get_report(audit_id: str) -> Optional[Tuple[str, bytes]]:
    db = get_db()
    doc = db["reports_fs.files"].find_one(
        {"metadata.audit_id": audit_id}, sort=[("uploadDate", DESCENDING)]
    )
    if not doc:
        return None
    bucket = get_gridfs_bucket()
    stream = bucket.open_download_stream(doc["_id"])
    return doc["filename"], stream.read()