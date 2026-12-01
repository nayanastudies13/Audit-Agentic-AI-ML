from typing import Any, Dict, List


class AgentService:
    @staticmethod
    def workflow_steps() -> List[Dict[str, str]]:
        return [
            {"name": "Planner Agent", "status": "pending"},
            {"name": "Data Agent", "status": "pending"},
            {"name": "Risk Agent", "status": "pending"},
            {"name": "Findings Agent", "status": "pending"},
            {"name": "Report Writer Agent", "status": "pending"},
            {"name": "Validation Agent", "status": "pending"},
        ]
