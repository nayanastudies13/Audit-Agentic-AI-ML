class RiskAgent:
    """
    Risk Agent

    Converts the validated audit metadata into a business risk summary.
    No hardcoded values are used.
    """

    def analyze(self, audit_data):

        metadata = audit_data["metadata"]

        total = int(metadata["report_population"])
        high = int(metadata["integrated_high"])
        low = int(metadata["integrated_low"])

        ml_high = int(metadata["ml_high"])
        ml_normal = int(metadata["ml_normal"])

        avg_score = metadata.get("average_ml_risk_score")

        high_percentage = round((high / total) * 100, 2) if total else 0
        low_percentage = round((low / total) * 100, 2) if total else 0

        ml_high_percentage = round((ml_high / total) * 100, 2) if total else 0
        ml_normal_percentage = round((ml_normal / total) * 100, 2) if total else 0

        return {
            "total_transactions": total,

            "high_risk_transactions": high,
            "low_risk_transactions": low,

            "high_risk_percentage": high_percentage,
            "low_risk_percentage": low_percentage,

            "ml_high_risk": ml_high,
            "ml_normal_risk": ml_normal,

            "ml_high_percentage": ml_high_percentage,
            "ml_normal_percentage": ml_normal_percentage,

            "average_ml_risk_score": avg_score,

            "risk_summary": {
                "report_population": total,
                "integrated_high": high,
                "integrated_low": low,
                "ca_fail": metadata["ca_fail"],
                "ca_pass": metadata["ca_pass"],
                "rule_violations": metadata["rule_violations"],
                "active_findings": metadata["active_findings"],
            }
        }