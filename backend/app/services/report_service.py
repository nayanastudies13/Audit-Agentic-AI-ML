from pathlib import Path
from typing import Optional


class ReportService:
    @staticmethod
    def resolve_report_path(report_path: Optional[str]) -> Optional[Path]:
        if not report_path:
            return None
        path = Path(report_path)
        if not path.is_absolute():
            path = Path.cwd() / path
        if path.exists():
            return path
        return None
