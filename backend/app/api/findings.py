from fastapi import APIRouter, HTTPException

from backend.app.services.audit_service import AuditService

router = APIRouter(prefix="/findings", tags=["findings"])


@router.get("/{audit_id}")
def fetch_findings(audit_id: str) -> dict:
    try:
        findings = AuditService.get_audit_findings(audit_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return {
        "audit_id": audit_id,
        "findings": findings,
        "total": len(findings),
    }
