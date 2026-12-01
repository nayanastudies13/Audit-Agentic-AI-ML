from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class WorkflowStep(BaseModel):
    name: str
    status: Literal["pending", "in_progress", "completed", "failed"]


class AuditStatusResponse(BaseModel):
    audit_id: str
    status: Literal["queued", "processing", "completed", "failed"]
    progress: int = Field(..., ge=0, le=100)
    stage: Optional[str] = None
    error: Optional[str] = None
    workflow: List[WorkflowStep]
    dataset_name: Optional[str] = None
    report_path: Optional[str] = None


class AuditCreateResponse(BaseModel):
    audit_id: str
    status: Literal["queued", "processing", "completed", "failed"]
    message: str
    dataset_name: str
    workflow: List[WorkflowStep]


class AuditSummary(BaseModel):
    total_population: Optional[int] = None
    ca_fail_transactions: Optional[int] = None
    ca_pass_transactions: Optional[int] = None
    integrated_high_risk_transactions: Optional[int] = None
    integrated_low_risk_transactions: Optional[int] = None
    ml_high_risk_transactions: Optional[int] = None
    ml_normal_risk_transactions: Optional[int] = None
    average_ml_risk_score: Optional[float] = None
    active_findings: Optional[int] = None
    rule_violations: Optional[int] = None
    management_actions: Optional[int] = None


class AuditRecord(BaseModel):
    audit_id: str
    status: Literal["queued", "processing", "completed", "failed"]
    progress: int = Field(..., ge=0, le=100)
    dataset_name: Optional[str] = None
    source_file: Optional[str] = None
    created_at: str
    updated_at: str
    summary: Optional[AuditSummary] = None
    metadata: Optional[Dict[str, Any]] = None
    findings: List[Dict[str, Any]] = []
    risk_data: Optional[Dict[str, Any]] = None
    management_actions: List[Dict[str, Any]] = []
    narrative: Optional[Dict[str, Any]] = None
    validation: Optional[Dict[str, Any]] = None
    report_path: Optional[str] = None
    transactions: List[Dict[str, Any]] = []
    workflow: List[WorkflowStep] = []
    error: Optional[str] = None


class FindingsResponse(BaseModel):
    audit_id: str
    findings: List[Dict[str, Any]] = []
    total: int


class TransactionsResponse(BaseModel):
    audit_id: str
    transactions: List[Dict[str, Any]] = []
    total: int
