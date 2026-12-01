from typing import Any, Dict, List

from pydantic import BaseModel


class FindingRecord(BaseModel):
    rule: str
    severity: str
    affected_transactions: int
    affected_percentage: float
    audit_significance: str
    recommended_action: str
    details: Dict[str, Any] = {}


class FindingsResponse(BaseModel):
    audit_id: str
    findings: List[FindingRecord] = []
    total: int
