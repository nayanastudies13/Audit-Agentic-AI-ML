from pydantic import BaseModel


class ReportResponse(BaseModel):
    audit_id: str
    filename: str
    download_url: str
