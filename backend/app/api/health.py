from datetime import datetime, timezone

from fastapi import APIRouter

from backend.app.db.mongo import ping

router = APIRouter()


@router.get("/health")
def health() -> dict:
    database_ok = ping()
    return {
        "status": "ok" if database_ok else "degraded",
        "database": "connected" if database_ok else "unreachable",
        "service": "risk-assessment-audit-api",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "agent_workflow": [
            "Planner Agent",
            "Data Agent",
            "Risk Agent",
            "Findings Agent",
            "Report Writer Agent",
            "Validation Agent",
        ],
    }
