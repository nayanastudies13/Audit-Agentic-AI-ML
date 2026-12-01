from __future__ import annotations

import copy
import hashlib
import logging
import math
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import numpy as np
except Exception:  # pragma: no cover - optional dependency in some environments
    np = None

from agents.data_agent import DataAgent
from agents.findings_agent import FindingsAgent
from agents.planner_agent import PlannerAgent
from agents.report_writer_agent import ReportWriterAgent
from agents.risk_agent import RiskAgent
from agents.validation_agent import ValidationAgent
from backend.app.core.config import REPORT_DIR, UPLOAD_DIR
from backend.app.db import audit_store
from reports.report_template import create_report

logger = logging.getLogger(__name__)


class AuditService:
    """Runs the agent workflow in a background thread and keeps every audit in MongoDB.

    Nothing important is kept in memory any more: status, progress, results, transaction rows
    and the Word report are all stored in MongoDB, so they survive a server restart.
    """

    _executor = ThreadPoolExecutor(max_workers=4)

    # ------------------------------------------------------------------ helpers
    @classmethod
    def _workflow_template(cls) -> List[Dict[str, str]]:
        return [
            {"name": "Planner Agent", "status": "pending"},
            {"name": "Data Agent", "status": "pending"},
            {"name": "Risk Agent", "status": "pending"},
            {"name": "Findings Agent", "status": "pending"},
            {"name": "Report Writer Agent", "status": "pending"},
            {"name": "Validation Agent", "status": "pending"},
        ]

    @classmethod
    def _utc_now(cls) -> str:
        return datetime.now(timezone.utc).isoformat()

    @classmethod
    def _safe_filename(cls, filename: str) -> str:
        candidate = Path(filename or "audit.xlsx").name
        candidate = candidate.replace(" ", "_")
        stem = Path(candidate).stem
        suffix = Path(candidate).suffix.lower()
        safe_stem = "".join(ch for ch in stem if ch.isalnum() or ch in {"_", "-"}) or "audit"
        if suffix not in {".xlsx", ".xls"}:
            suffix = ".xlsx"
        return f"{safe_stem}{suffix}"

    @classmethod
    def _serialize_value(cls, value: Any) -> Any:
        """Convert pandas/numpy/date values into plain Python types that MongoDB and JSON accept.

        NaN / Infinity are turned into None (JSON null): FastAPI cannot send NaN in a response.
        """
        if isinstance(value, float):
            return float(value) if math.isfinite(value) else None

        if isinstance(value, (str, int, bool)) or value is None:
            return value

        if isinstance(value, (datetime, date, time, timedelta, Decimal)):
            return str(value)

        if isinstance(value, Path):
            return str(value)

        if np is not None and isinstance(value, np.generic):
            return cls._serialize_value(value.item())

        if hasattr(value, "tolist") and not isinstance(value, (str, bytes)):
            try:
                return cls._serialize_value(value.tolist())
            except Exception:
                pass

        if hasattr(value, "to_dict"):
            try:
                return cls._serialize_value(value.to_dict(orient="records"))
            except Exception:
                try:
                    return cls._serialize_value(value.to_dict())
                except Exception:
                    pass

        if isinstance(value, dict):
            return {str(key): cls._serialize_value(item) for key, item in value.items()}
        if isinstance(value, (list, tuple, set)):
            return [cls._serialize_value(item) for item in value]
        if hasattr(value, "__dict__") and not hasattr(value, "__iter__"):
            return {str(key): cls._serialize_value(item) for key, item in vars(value).items()}
        return str(value)

    @classmethod
    def _mark_workflow_step(cls, job: Dict[str, Any], step_name: str, status: str) -> None:
        for step in job["workflow"]:
            if step["name"] == step_name:
                step["status"] = status
                break

    @classmethod
    def _checkpoint(
        cls,
        job: Dict[str, Any],
        *,
        status: Optional[str] = None,
        progress: Optional[int] = None,
        step: Optional[Tuple[str, str]] = None,
    ) -> None:
        """Update the in-memory job and save the new state to MongoDB."""
        if status is not None:
            job["status"] = status
        if progress is not None:
            job["progress"] = progress
        if step is not None:
            cls._mark_workflow_step(job, step[0], step[1])
        job["updated_at"] = cls._utc_now()
        audit_store.update_audit(
            job["audit_id"],
            {
                "status": job["status"],
                "progress": job["progress"],
                "workflow": job["workflow"],
                "error": job.get("error"),
                "updated_at": job["updated_at"],
            },
        )

    # ------------------------------------------------------------------ start
    @classmethod
    def create_audit_job(cls, file_name: str) -> Dict[str, Any]:
        audit_id = str(uuid.uuid4())
        now = cls._utc_now()
        job = {
            "audit_id": audit_id,
            "status": "queued",
            "progress": 0,
            "dataset_name": file_name,
            "source_file": file_name,
            "workflow": cls._workflow_template(),
            "created_at": now,
            "updated_at": now,
            "error": None,
            "report_path": None,
            "transaction_count": 0,
        }
        audit_store.create_audit(job)
        return job

    @classmethod
    def store_uploaded_file(cls, upload_file_name: str, file_bytes: bytes) -> Path:
        """Temporary working copy on disk (the audit engine reads from a file). Deleted afterwards."""
        safe_name = cls._safe_filename(upload_file_name)
        destination = UPLOAD_DIR / f"{uuid.uuid4()}_{safe_name}"
        destination.write_bytes(file_bytes)
        return destination

    @classmethod
    def start_audit(cls, uploaded_file_name: str, file_bytes: bytes) -> Dict[str, Any]:
        job = cls.create_audit_job(uploaded_file_name)
        dataset_path = cls.store_uploaded_file(uploaded_file_name, file_bytes)
        job["source_file"] = dataset_path.name
        job["file_size_bytes"] = len(file_bytes)
        job["file_sha256"] = hashlib.sha256(file_bytes).hexdigest()
        audit_store.update_audit(
            job["audit_id"],
            {
                "source_file": job["source_file"],
                "file_size_bytes": job["file_size_bytes"],
                "file_sha256": job["file_sha256"],
            },
        )

        # The worker thread owns `job`; the API gets its own snapshot.
        snapshot = copy.deepcopy(job)
        cls._executor.submit(cls._process_audit, job, dataset_path)
        return snapshot

    # ------------------------------------------------------------------ worker
    @classmethod
    def _process_audit(cls, job: Dict[str, Any], dataset_path: Path) -> None:
        audit_id = job["audit_id"]
        report_file = REPORT_DIR / f"Final_Audit_Report_{audit_id}.docx"
        try:
            cls._checkpoint(job, status="processing", progress=5, step=("Planner Agent", "in_progress"))

            planner = PlannerAgent()
            try:
                planner.create_plan(str(dataset_path))
            except TypeError:
                planner.create_plan()
            cls._mark_workflow_step(job, "Planner Agent", "completed")

            cls._checkpoint(job, progress=20, step=("Data Agent", "in_progress"))
            data_agent = DataAgent()
            audit_data = data_agent.collect_data(str(dataset_path))
            if not isinstance(audit_data, dict):
                raise ValueError("Data Agent did not return a valid dictionary.")
            cls._mark_workflow_step(job, "Data Agent", "completed")

            cls._checkpoint(job, progress=40, step=("Risk Agent", "in_progress"))
            risk_agent = RiskAgent()
            risk_data = risk_agent.analyze(audit_data)
            cls._mark_workflow_step(job, "Risk Agent", "completed")

            cls._checkpoint(job, progress=55, step=("Findings Agent", "in_progress"))
            findings_agent = FindingsAgent()
            try:
                finding_data = findings_agent.analyze(audit_data)
            except TypeError:
                finding_data = findings_agent.analyze()
            findings = finding_data.get("findings", [])
            management_actions = finding_data.get("management_actions", [])
            cls._mark_workflow_step(job, "Findings Agent", "completed")

            cls._checkpoint(job, progress=70, step=("Report Writer Agent", "in_progress"))
            report_writer = ReportWriterAgent()
            report_payload = {
                "metadata": audit_data["metadata"],
                "risk_analysis": risk_data,
                "findings": findings,
                "management_actions": management_actions,
            }
            narrative = report_writer.generate(report_payload)
            if not isinstance(narrative, dict):
                raise ValueError("Report Writer Agent did not return a valid narrative dictionary.")
            cls._mark_workflow_step(job, "Report Writer Agent", "completed")

            cls._checkpoint(job, progress=85, step=("Validation Agent", "in_progress"))
            validator = ValidationAgent()
            validation_input = {
                "findings": findings,
                "management_actions": management_actions,
                "risk_analysis": risk_data,
            }
            validation = validator.validate(validation_input, audit_data)
            validation_status = validation.get("status", "FAILED")
            if validation_status != "PASSED":
                raise ValueError(
                    "Validation Agent did not pass the current audit data: "
                    + "; ".join(validation.get("errors", ["Unknown validation error"]))
                )
            cls._mark_workflow_step(job, "Validation Agent", "completed")

            # The report is written to a per-audit temporary file, then stored in MongoDB.
            generated_path = create_report(
                output_path=str(report_file),
                metadata=audit_data["metadata"],
                risk_data=risk_data,
                findings=findings,
                management_actions=management_actions,
                narrative=narrative,
                validation=validation,
            )
            if generated_path is None:
                generated_path = report_file

            generated_path = Path(generated_path).resolve()
            if not generated_path.exists():
                raise FileNotFoundError(
                    f"Report generation completed without creating the expected file: {generated_path}"
                )

            transactions: Any = []
            if isinstance(audit_data.get("audit_data"), list):
                transactions = audit_data["audit_data"]
            else:
                try:
                    transactions = audit_data["audit_data"].to_dict(orient="records")
                except Exception:
                    transactions = []

            # Save the heavy parts first; the audit only becomes "completed" when everything is stored.
            transaction_rows = cls._serialize_value(transactions)
            transaction_count = audit_store.save_transactions(audit_id, transaction_rows)

            report_filename = f"Final_Audit_Report_{audit_id[:8]}.docx"
            audit_store.save_report(audit_id, report_filename, generated_path.read_bytes())

            metadata = cls._serialize_value(audit_data.get("metadata", {}))
            job["status"] = "completed"
            job["progress"] = 100
            job["report_path"] = report_filename
            job["updated_at"] = cls._utc_now()
            audit_store.update_audit(
                audit_id,
                {
                    "status": "completed",
                    "progress": 100,
                    "summary": metadata,
                    "metadata": metadata,
                    "findings": cls._serialize_value(findings),
                    "risk_data": cls._serialize_value(risk_data),
                    "management_actions": cls._serialize_value(management_actions),
                    "narrative": cls._serialize_value(narrative),
                    "validation": cls._serialize_value(validation),
                    "report_path": report_filename,
                    "transaction_count": transaction_count,
                    "workflow": job["workflow"],
                    "error": None,
                    "updated_at": job["updated_at"],
                },
            )
        except Exception as exc:  # pragma: no cover - defensive runtime handler
            logger.exception("Audit %s failed", audit_id)
            for step in job["workflow"]:
                if step["status"] in {"pending", "in_progress"}:
                    step["status"] = "failed"
            job["error"] = str(exc)
            job["status"] = "failed"
            job["progress"] = 100
            job["updated_at"] = cls._utc_now()
            try:
                audit_store.update_audit(
                    audit_id,
                    {
                        "status": "failed",
                        "progress": 100,
                        "workflow": job["workflow"],
                        "error": job["error"],
                        "updated_at": job["updated_at"],
                    },
                )
            except Exception:  # noqa: BLE001 - e.g. MongoDB is down; nothing more we can do
                logger.exception("Could not save the failure state of audit %s", audit_id)
        finally:
            # MongoDB now holds the data, so the temporary files are not needed any more.
            for temp_file in (dataset_path, report_file):
                try:
                    Path(temp_file).unlink(missing_ok=True)
                except Exception:  # noqa: BLE001
                    logger.warning("Could not delete temporary file %s", temp_file)

    # ------------------------------------------------------------------ reads
    @classmethod
    def ensure_job(cls, audit_id: str) -> Dict[str, Any]:
        job = audit_store.get_audit(audit_id)
        if job is None:
            raise KeyError(f"Audit not found: {audit_id}")
        return job

    @classmethod
    def list_audits(
        cls, limit: int = 50, skip: int = 0
    ) -> Tuple[List[Dict[str, Any]], int]:
        return audit_store.list_audits(limit, skip)

    @classmethod
    def _build_audit_payload(cls, job: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "audit_id": job["audit_id"],
            "status": job["status"],
            "progress": job["progress"],
            "dataset_name": job.get("dataset_name"),
            "source_file": job.get("source_file"),
            "created_at": job["created_at"],
            "updated_at": job["updated_at"],
            "summary": job.get("summary"),
            "metadata": job.get("metadata"),
            "findings": job.get("findings", []),
            "risk_data": job.get("risk_data"),
            "management_actions": job.get("management_actions", []),
            "narrative": job.get("narrative"),
            "validation": job.get("validation"),
            "report_path": job.get("report_path"),
            "transaction_count": job.get("transaction_count", 0),
            "transactions": [],
            "workflow": job.get("workflow", []),
            "error": job.get("error"),
        }

    @classmethod
    def get_audit_record(cls, audit_id: str, include_transactions: bool = False) -> Dict[str, Any]:
        job = cls.ensure_job(audit_id)
        payload = cls._build_audit_payload(job)
        if include_transactions and job["status"] == "completed":
            payload["transactions"] = audit_store.get_transactions(audit_id)
        return payload

    @classmethod
    def get_audit_findings(cls, audit_id: str) -> List[Dict[str, Any]]:
        job = cls.ensure_job(audit_id)
        return job.get("findings", [])

    @classmethod
    def get_audit_transactions(
        cls, audit_id: str, skip: int = 0, limit: Optional[int] = None
    ) -> Tuple[List[Dict[str, Any]], int]:
        """Return (rows, total_rows_for_this_audit)."""
        job = cls.ensure_job(audit_id)
        if job["status"] != "completed":
            return [], 0
        return audit_store.get_transactions(audit_id, skip, limit), job.get("transaction_count", 0)

    @classmethod
    def get_report(cls, audit_id: str) -> Optional[Tuple[str, bytes]]:
        cls.ensure_job(audit_id)  # raises KeyError (-> 404) when the audit does not exist
        return audit_store.get_report(audit_id)

    @classmethod
    def delete_audit(cls, audit_id: str) -> bool:
        job = cls.ensure_job(audit_id)
        if job["status"] in {"queued", "processing"}:
            raise ValueError("This audit is still running and cannot be deleted yet.")
        return audit_store.delete_audit(audit_id)
