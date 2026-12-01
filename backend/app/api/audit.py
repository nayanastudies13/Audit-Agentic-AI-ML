from pathlib import Path
from typing import Optional

from fastapi import APIRouter, File, HTTPException, Query, Response, UploadFile

from backend.app.core.config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE_MB
from backend.app.services.audit_service import AuditService

router = APIRouter(prefix="/audits", tags=["audits"])

DOCX_MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


@router.post("")
async def create_audit(file: UploadFile = File(...)) -> dict:
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file was provided.")

    extension = Path(file.filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Unsupported file type. Please upload an Excel workbook (.xlsx or .xls).")

    file_bytes = await file.read()
    if len(file_bytes) > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"File size exceeds the {MAX_FILE_SIZE_MB} MB limit.")

    job = AuditService.start_audit(file.filename, file_bytes)
    return {
        "audit_id": job["audit_id"],
        "status": job["status"],
        "message": "Audit workflow started successfully.",
        "dataset_name": job["dataset_name"],
        "workflow": job["workflow"],
    }


@router.get("")
def list_audits(
    limit: int = Query(50, ge=1, le=200),
    skip: int = Query(0, ge=0),
) -> dict:
    """Return a newest-first page of persisted audit history."""
    audits, total = AuditService.list_audits(limit, skip)
    return {"audits": audits, "total": total, "limit": limit, "skip": skip}


@router.get("/{audit_id}")
def get_audit(audit_id: str, include_transactions: bool = False) -> dict:
    try:
        record = AuditService.get_audit_record(audit_id, include_transactions=include_transactions)
        if record["status"] in {"processing", "queued"} and not record.get("metadata"):
            raise HTTPException(status_code=202, detail="Audit is still running. Results will appear once the workflow completes.")
        return record
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except HTTPException:
        raise


@router.delete("/{audit_id}")
def delete_audit(audit_id: str) -> dict:
    try:
        deleted = AuditService.delete_audit(audit_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"audit_id": audit_id, "deleted": deleted}


@router.get("/{audit_id}/status")
def get_audit_status(audit_id: str) -> dict:
    try:
        job = AuditService.ensure_job(audit_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return {
        "audit_id": job["audit_id"],
        "status": job["status"],
        "progress": job["progress"],
        "stage": next((step["name"] for step in job["workflow"] if step["status"] == "in_progress"), None),
        "workflow": job["workflow"],
        "error": job.get("error"),
        "dataset_name": job.get("dataset_name"),
        "report_path": job.get("report_path"),
    }


@router.get("/{audit_id}/findings")
def get_audit_findings(audit_id: str) -> dict:
    try:
        findings = AuditService.get_audit_findings(audit_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return {
        "audit_id": audit_id,
        "findings": findings,
        "total": len(findings),
    }


@router.get("/{audit_id}/transactions")
def get_audit_transactions(
    audit_id: str,
    skip: int = Query(0, ge=0),
    limit: Optional[int] = Query(None, ge=1, le=100000),
) -> dict:
    """Without skip/limit this returns every row (same as before). Use them for paging."""
    try:
        transactions, total = AuditService.get_audit_transactions(audit_id, skip, limit)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return {
        "audit_id": audit_id,
        "transactions": transactions,
        "total": total,
        "skip": skip,
        "limit": limit,
    }


@router.get("/{audit_id}/report")
def download_report(audit_id: str):
    try:
        report = AuditService.get_report(audit_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    if not report:
        raise HTTPException(status_code=404, detail="No report is available yet for this audit.")

    filename, content = report
    return Response(
        content=content,
        media_type=DOCX_MEDIA_TYPE,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
