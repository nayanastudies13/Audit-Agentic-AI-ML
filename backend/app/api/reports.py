from fastapi import APIRouter, HTTPException, Response

from backend.app.services.audit_service import AuditService

router = APIRouter(prefix="/reports", tags=["reports"])

DOCX_MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


@router.get("/{audit_id}")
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
