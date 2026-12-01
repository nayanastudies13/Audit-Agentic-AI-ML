class ValidationAgent:
    """
    Final validation agent for the Agentic AI audit workflow.

    Purpose:
    - Validate that the generated report data is consistent with
      the current audit dataset.
    - Ensure required audit metrics are available.
    - Ensure finding counts match the current audit engine output.
    - Prevent report generation when source and report data disagree.

    Important:
    This agent does NOT use hardcoded reference-dataset values.
    All validation is based on the current audit run.
    """

    def validate(self, report_data, source_data):

        errors = []

        # ---------------------------------------------------------
        # 1. Basic input validation
        # ---------------------------------------------------------

        if not isinstance(report_data, dict):
            return {
                "status": "FAILED",
                "errors": ["Report data must be a dictionary."]
            }

        if not isinstance(source_data, dict):
            return {
                "status": "FAILED",
                "errors": ["Source data must be a dictionary."]
            }

        metadata = source_data.get("metadata", {})

        if not isinstance(metadata, dict):
            errors.append("Audit metadata is missing or invalid.")
            metadata = {}

        # ---------------------------------------------------------
        # 2. Required audit values
        # ---------------------------------------------------------

        required_fields = [
            "report_population",
            "integrated_high",
            "integrated_low",
            "active_findings"
        ]

        for field in required_fields:

            value = metadata.get(field)

            if value is None:
                errors.append(
                    f"Missing validated audit value: {field}."
                )

        # ---------------------------------------------------------
        # Stop early if essential metadata is unavailable
        # ---------------------------------------------------------

        if errors:
            return {
                "status": "FAILED",
                "errors": errors
            }

        # ---------------------------------------------------------
        # 3. Validate population
        # ---------------------------------------------------------

        try:
            report_population = int(
                metadata["report_population"]
            )
        except (TypeError, ValueError):

            errors.append(
                "Report population is not a valid integer."
            )

            report_population = None

        if report_population is not None:

            if report_population <= 0:

                errors.append(
                    "Report population must be greater than zero."
                )

        # ---------------------------------------------------------
        # 4. Validate integrated risk counts
        # ---------------------------------------------------------

        try:
            integrated_high = int(
                metadata["integrated_high"]
            )

            integrated_low = int(
                metadata["integrated_low"]
            )

        except (TypeError, ValueError):

            errors.append(
                "Integrated risk counts must be valid integers."
            )

            integrated_high = None
            integrated_low = None

        if (
            integrated_high is not None
            and integrated_low is not None
            and report_population is not None
        ):

            if integrated_high < 0:
                errors.append(
                    "Integrated HIGH count cannot be negative."
                )

            if integrated_low < 0:
                errors.append(
                    "Integrated LOW count cannot be negative."
                )

            # HIGH + LOW must equal the current audit population
            if (
                integrated_high + integrated_low
                != report_population
            ):

                errors.append(
                    "Integrated HIGH and LOW counts "
                    "do not reconcile with report population."
                )

        # ---------------------------------------------------------
        # 5. Validate finding count
        # ---------------------------------------------------------

        try:
            expected_findings = int(
                metadata["active_findings"]
            )
        except (TypeError, ValueError):

            errors.append(
                "Active finding count is not a valid integer."
            )

            expected_findings = None

        findings = report_data.get("findings", [])

        if findings is None:
            findings = []

        if not isinstance(findings, list):

            errors.append(
                "Report findings must be provided as a list."
            )

            findings = []

        if expected_findings is not None:

            actual_findings = len(findings)

            if actual_findings != expected_findings:

                errors.append(
                    "Finding count does not match source data: "
                    f"expected {expected_findings}, "
                    f"received {actual_findings}."
                )

        # ---------------------------------------------------------
        # 6. Validate management actions
        # ---------------------------------------------------------

        management_actions = report_data.get(
            "management_actions",
            []
        )

        if management_actions is None:
            management_actions = []

        if not isinstance(management_actions, list):

            errors.append(
                "Management actions must be provided as a list."
            )

        elif expected_findings is not None:

            # Current design generates one recommended action
            # for each finding.
            if len(management_actions) != expected_findings:

                errors.append(
                    "Management action count does not match "
                    "the active finding count: "
                    f"expected {expected_findings}, "
                    f"received {len(management_actions)}."
                )

        # ---------------------------------------------------------
        # 7. Validate risk-analysis population
        # ---------------------------------------------------------

        risk_analysis = report_data.get(
            "risk_analysis",
            {}
        )

        if risk_analysis:

            if not isinstance(risk_analysis, dict):

                errors.append(
                    "Risk analysis data must be a dictionary."
                )

            else:

                risk_total = risk_analysis.get(
                    "total_transactions"
                )

                if risk_total is not None:

                    try:
                        risk_total = int(risk_total)

                        if (
                            report_population is not None
                            and risk_total != report_population
                        ):

                            errors.append(
                                "Risk analysis population does not "
                                "match the audit population."
                            )

                    except (TypeError, ValueError):

                        errors.append(
                            "Risk analysis transaction count "
                            "is not a valid integer."
                        )

        # ---------------------------------------------------------
        # 8. Validate risk distribution if available
        # ---------------------------------------------------------

        risk_distribution = source_data.get(
            "risk_distribution",
            []
        )

        if risk_distribution is not None:

            if not isinstance(risk_distribution, list):

                errors.append(
                    "Risk distribution must be provided as a list."
                )

        # ---------------------------------------------------------
        # 9. Validate source audit data
        # ---------------------------------------------------------

        audit_data = source_data.get("audit_data")

        if audit_data is not None:

            try:

                # Pandas DataFrame support without importing pandas
                # unnecessarily.
                actual_rows = len(audit_data)

                if (
                    report_population is not None
                    and actual_rows != report_population
                ):

                    errors.append(
                        "Audit data row count does not match "
                        "the report population: "
                        f"expected {report_population}, "
                        f"received {actual_rows}."
                    )

            except TypeError:

                errors.append(
                    "Audit data could not be validated."
                )

        # ---------------------------------------------------------
        # 10. Validate basic numerical consistency
        # ---------------------------------------------------------

        numeric_fields = [
            "ca_fail",
            "ca_pass",
            "ml_high",
            "ml_normal",
            "rule_violations",
            "management_actions"
        ]

        for field in numeric_fields:

            if field not in metadata:
                continue

            value = metadata.get(field)

            if value is None:
                continue

            try:
                numeric_value = int(value)

                if numeric_value < 0:

                    errors.append(
                        f"{field} cannot be negative."
                    )

            except (TypeError, ValueError):

                errors.append(
                    f"{field} must be a valid numeric value."
                )

        # ---------------------------------------------------------
        # 11. Validate CA reconciliation when available
        # ---------------------------------------------------------

        ca_fail = metadata.get("ca_fail")
        ca_pass = metadata.get("ca_pass")

        if (
            ca_fail is not None
            and ca_pass is not None
            and report_population is not None
        ):

            try:

                ca_fail = int(ca_fail)
                ca_pass = int(ca_pass)

                if ca_fail + ca_pass != report_population:

                    errors.append(
                        "CA FAIL and CA PASS counts do not "
                        "reconcile with report population."
                    )

            except (TypeError, ValueError):

                errors.append(
                    "CA FAIL/CA PASS values are invalid."
                )

        # ---------------------------------------------------------
        # 12. Validate ML reconciliation when available
        # ---------------------------------------------------------

        ml_high = metadata.get("ml_high")
        ml_normal = metadata.get("ml_normal")

        if (
            ml_high is not None
            and ml_normal is not None
            and report_population is not None
        ):

            try:

                ml_high = int(ml_high)
                ml_normal = int(ml_normal)

                if ml_high + ml_normal != report_population:

                    errors.append(
                        "ML High and ML Normal counts do not "
                        "reconcile with report population."
                    )

            except (TypeError, ValueError):

                errors.append(
                    "ML High/ML Normal values are invalid."
                )

        # ---------------------------------------------------------
        # 13. Final validation result
        # ---------------------------------------------------------

        if errors:

            return {
                "status": "FAILED",
                "errors": errors
            }

        return {
            "status": "PASSED",
            "errors": []
        }