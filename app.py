# ==========================================================
# app.py
# RISK ASSESSMENT & AUTOMATED AUDIT REPORTING SYSTEM
# USING AGENTIC AI & MACHINE LEARNING
# ==========================================================

import os
import sys
from pathlib import Path

from agents.planner_agent import PlannerAgent
from agents.data_agent import DataAgent
from agents.risk_agent import RiskAgent
from agents.findings_agent import FindingsAgent
from agents.report_writer_agent import ReportWriterAgent
from agents.validation_agent import ValidationAgent

from reports.report_template import create_report


# ==========================================================
# PROJECT PATHS
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR / "reports"

DEFAULT_DATASET = (
    DATA_DIR
    / "Retail-Audit-Dataset-and-Rules-India-2026-Updated (1).xlsx"
)


# ==========================================================
# DISPLAY HELPERS
# ==========================================================

def print_separator(char="=", length=80):
    print(char * length)


def print_header():
    print_separator()

    print(
        "RISK ASSESSMENT & AUTOMATED AUDIT REPORTING SYSTEM"
    )

    print(
        "USING AGENTIC AI & MACHINE LEARNING"
    )

    print_separator()


def print_step(step_number, total_steps, title):
    print()
    print_separator("-", 80)

    print(
        f"[{step_number}/{total_steps}] {title}"
    )

    print_separator("-", 80)


# ==========================================================
# DATASET VALIDATION
# ==========================================================

def validate_dataset_path(dataset_path):
    """
    Validate that the uploaded/provided dataset exists
    and is an Excel file.
    """

    if dataset_path is None:
        raise ValueError(
            "No dataset path was provided."
        )

    dataset_path = Path(dataset_path)

    # Convert relative path to absolute path.
    if not dataset_path.is_absolute():
        dataset_path = (
            BASE_DIR / dataset_path
        ).resolve()

    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Dataset not found:\n{dataset_path}"
        )

    if not dataset_path.is_file():
        raise ValueError(
            f"Dataset path is not a file:\n{dataset_path}"
        )

    allowed_extensions = {
        ".xlsx",
        ".xls",
    }

    if dataset_path.suffix.lower() not in allowed_extensions:
        raise ValueError(
            "Unsupported dataset format. "
            "Please provide an Excel file (.xlsx or .xls)."
        )

    return dataset_path


# ==========================================================
# PRINT AUDIT SUMMARY
# ==========================================================

def print_audit_summary(metadata):
    """
    Print the current audit results.

    These values come from the current uploaded dataset.
    """

    print()
    print_separator("-", 80)
    print("CURRENT AUDIT RESULTS")
    print_separator("-", 80)

    current_population = metadata.get(
        "report_population",
        0,
    )

    ca_fail = metadata.get(
        "ca_fail",
        0,
    )

    ca_pass = metadata.get(
        "ca_pass",
        0,
    )

    integrated_high = metadata.get(
        "integrated_high",
        0,
    )

    integrated_low = metadata.get(
        "integrated_low",
        0,
    )

    ml_high = metadata.get(
        "ml_high",
        0,
    )

    ml_normal = metadata.get(
        "ml_normal",
        0,
    )

    rule_violations = metadata.get(
        "rule_violations",
        0,
    )

    active_findings = metadata.get(
        "active_findings",
        0,
    )

    average_score = metadata.get(
        "average_ml_risk_score"
    )

    print(
        f"Current Audit Population : "
        f"{current_population:,}"
    )

    print(
        f"CA FAIL Transactions      : "
        f"{ca_fail:,}"
    )

    print(
        f"CA PASS Transactions      : "
        f"{ca_pass:,}"
    )

    print(
        f"Integrated HIGH Risk      : "
        f"{integrated_high:,}"
    )

    print(
        f"Integrated LOW Risk       : "
        f"{integrated_low:,}"
    )

    print(
        f"ML HIGH Risk              : "
        f"{ml_high:,}"
    )

    print(
        f"ML Normal Risk            : "
        f"{ml_normal:,}"
    )

    if average_score is not None:

        try:
            print(
                f"Average ML Risk Score    : "
                f"{float(average_score):.2f}"
            )
        except (
            TypeError,
            ValueError,
        ):
            print(
                f"Average ML Risk Score    : "
                f"{average_score}"
            )

    print(
        f"Rule-Failure Instances    : "
        f"{rule_violations:,}"
    )

    print(
        f"Active Findings           : "
        f"{active_findings:,}"
    )

    print_separator("-", 80)


# ==========================================================
# MAIN AGENTIC AUDIT WORKFLOW
# ==========================================================

def run_agentic_audit(dataset_path):
    """
    Execute the complete Agentic AI audit workflow.

    Workflow:

        Dataset
            ↓
        Planner Agent
            ↓
        Data Agent
            ↓
        Existing ML + CA Engine
            ↓
        Risk Agent
            ↓
        Findings Agent
            ↓
        Report Writer Agent
            ↓
        Validation Agent
            ↓
        Final Audit Report
    """

    dataset_path = validate_dataset_path(
        dataset_path
    )

    # ------------------------------------------------------
    # CREATE OUTPUT DIRECTORY
    # ------------------------------------------------------

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # ------------------------------------------------------
    # DISPLAY HEADER
    # ------------------------------------------------------

    print_header()

    print()
    print(
        f"Dataset: {dataset_path.name}"
    )

    print(
        f"Location: {dataset_path}"
    )

    # ======================================================
    # 1. PLANNER AGENT
    # ======================================================

    print_step(
        1,
        6,
        "Planner Agent",
    )

    planner = PlannerAgent()

    # Some earlier PlannerAgent implementations may
    # accept dataset_path, while older versions may not.
    # Prefer the dataset-aware version.
    try:

        plan = planner.create_plan(
            str(dataset_path)
        )

    except TypeError:

        plan = planner.create_plan()

    print(
        "OK Audit workflow planned"
    )

    # ======================================================
    # 2. DATA AGENT
    # ======================================================

    print_step(
        2,
        6,
        "Data Agent",
    )

    data_agent = DataAgent()

    # IMPORTANT:
    # The Data Agent must process the CURRENT dataset.
    # It must NOT read the old static CSV audit outputs.
    audit_data = data_agent.collect_data(
        str(dataset_path)
    )

    if not isinstance(
        audit_data,
        dict,
    ):
        raise ValueError(
            "Data Agent did not return a valid dictionary."
        )

    if "metadata" not in audit_data:
        raise ValueError(
            "Data Agent output is missing 'metadata'."
        )

    if "audit_data" not in audit_data:
        raise ValueError(
            "Data Agent output is missing 'audit_data'."
        )

    print(
        "OK Current dataset processed through "
        "the ML + CA audit engine"
    )

    print_audit_summary(
        audit_data["metadata"]
    )

    # ======================================================
    # 3. RISK AGENT
    # ======================================================

    print_step(
        3,
        6,
        "Risk Agent",
    )

    risk_agent = RiskAgent()

    risk_data = risk_agent.analyze(
        audit_data
    )

    if not isinstance(
        risk_data,
        dict,
    ):
        raise ValueError(
            "Risk Agent did not return a valid dictionary."
        )

    print(
        "OK Risk analysis completed"
    )

    # ======================================================
    # 4. FINDINGS AGENT
    # ======================================================

    print_step(
        4,
        6,
        "Findings Agent",
    )

    findings_agent = FindingsAgent()

    # IMPORTANT:
    # Findings must come from the CURRENT audit result,
    # not from old audit_findings.csv files.
    try:

        finding_data = findings_agent.analyze(
            audit_data
        )

    except TypeError:

        # Compatibility fallback for older agent
        # implementations.
        finding_data = findings_agent.analyze()

    if not isinstance(
        finding_data,
        dict,
    ):
        raise ValueError(
            "Findings Agent did not return a valid dictionary."
        )

    findings = finding_data.get(
        "findings",
        [],
    )

    management_actions = finding_data.get(
        "management_actions",
        [],
    )

    finding_count = finding_data.get(
        "finding_count",
        len(findings),
    )

    action_count = finding_data.get(
        "action_count",
        len(management_actions),
    )

    print(
        f"OK {finding_count} findings analyzed"
    )

    print(
        f"OK {action_count} management action "
        f"recommendations prepared"
    )

    # ======================================================
    # 5. REPORT WRITER AGENT
    # ======================================================

    print_step(
        5,
        6,
        "Report Writer Agent",
    )

    report_writer = ReportWriterAgent()

    report_payload = {

        # Current audit metadata
        "metadata": audit_data[
            "metadata"
        ],

        # Current risk analysis
        "risk_analysis": risk_data,

        # Current findings
        "findings": findings,

        # Current management recommendations
        "management_actions": management_actions,
    }

    narrative = report_writer.generate(
        report_payload
    )

    if not isinstance(
        narrative,
        dict,
    ):
        raise ValueError(
            "Report Writer Agent did not return "
            "a valid narrative dictionary."
        )

    print(
        "OK Audit narrative generated"
    )

    # ======================================================
    # 6. VALIDATION AGENT
    # ======================================================

    print_step(
        6,
        6,
        "Validation Agent",
    )

    validator = ValidationAgent()

    # IMPORTANT:
    # Pass the complete current audit information
    # so the Validation Agent can reconcile:
    #
    # findings
    # management actions
    # risk analysis
    # population
    # source audit data
    validation_input = {

        "findings": findings,

        "management_actions": (
            management_actions
        ),

        "risk_analysis": risk_data,
    }

    validation = validator.validate(
        validation_input,
        audit_data,
    )

    if not isinstance(
        validation,
        dict,
    ):
        raise ValueError(
            "Validation Agent did not return "
            "a valid validation result."
        )

    validation_status = validation.get(
        "status",
        "FAILED",
    )

    print(
        f"OK Validation status: "
        f"{validation_status}"
    )

    # ------------------------------------------------------
    # DISPLAY VALIDATION ERRORS
    # ------------------------------------------------------

    validation_errors = validation.get(
        "errors",
        [],
    )

    if validation_errors:

        print()
        print(
            "Validation errors:"
        )

        for error in validation_errors:

            print(
                f" - {error}"
            )

    # ------------------------------------------------------
    # STOP REPORT GENERATION IF VALIDATION FAILED
    # ------------------------------------------------------

    if validation_status != "PASSED":

        print()
        print_separator()

        print(
            "ERROR: REPORT GENERATION STOPPED"
        )

        print(
            "The Validation Agent detected "
            "inconsistencies in the audit results."
        )

        print_separator()

        for error in validation_errors:

            print(
                f" - {error}"
            )

        return None

    # ======================================================
    # FINAL REPORT GENERATION
    # ======================================================

    print()
    print_separator()

    print(
        "GENERATING FINAL AUDIT REPORT"
    )

    print_separator()

    output_path = (
        REPORT_DIR
        / "Final_Audit_Report.docx"
    )

    # ------------------------------------------------------
    # CREATE DOCX
    # ------------------------------------------------------

    generated_path = create_report(

        output_path=str(
            output_path
        ),

        metadata=audit_data[
            "metadata"
        ],

        risk_data=risk_data,

        findings=findings,

        management_actions=(
            management_actions
        ),

        narrative=narrative,

        validation=validation,
    )

    # create_report returns output_path in
    # the corrected report template.
    if generated_path is None:

        generated_path = output_path

    generated_path = Path(
        generated_path
    ).resolve()

    # ------------------------------------------------------
    # VERIFY REPORT EXISTS
    # ------------------------------------------------------

    if not generated_path.exists():

        raise FileNotFoundError(
            "Report generation completed without "
            f"creating the expected file:\n"
            f"{generated_path}"
        )

    # ======================================================
    # FINAL SUCCESS MESSAGE
    # ======================================================

    print()
    print_separator()

    print(
        "FINAL REPORT GENERATED SUCCESSFULLY"
    )

    print_separator()

    print()
    print(
        f"OK Dataset              : "
        f"{dataset_path.name}"
    )

    print(
        f"OK Transactions analyzed: "
        f"{audit_data['metadata'].get('report_population', 0):,}"
    )

    print(
        f"OK CA FAIL              : "
        f"{audit_data['metadata'].get('ca_fail', 0):,}"
    )

    print(
        f"OK Integrated HIGH      : "
        f"{audit_data['metadata'].get('integrated_high', 0):,}"
    )

    print(
        f"OK Findings             : "
        f"{len(findings):,}"
    )

    print(
        f"OK Management Actions   : "
        f"{len(management_actions):,}"
    )

    print(
        f"OK Validation           : "
        f"{validation_status}"
    )

    print()
    print(
        f"OK Report: {generated_path}"
    )

    print()
    print(
        "Agentic audit workflow completed successfully."
    )

    print_separator()

    return {
        "dataset": str(dataset_path),

        "audit_data": audit_data,

        "risk_data": risk_data,

        "findings": findings,

        "management_actions": (
            management_actions
        ),

        "narrative": narrative,

        "validation": validation,

        "report_path": str(
            generated_path
        ),
    }


# ==========================================================
# COMMAND-LINE ENTRY POINT
# ==========================================================

def main():
    """
    Command-line entry point.

    Usage:

        python app.py

    or:

        python app.py "data\\unseen_test_dataset.xlsx"
    """

    # ------------------------------------------------------
    # DATASET ARGUMENT
    # ------------------------------------------------------

    if len(sys.argv) > 1:

        dataset_path = sys.argv[1]

    else:

        dataset_path = DEFAULT_DATASET

        print()
        print(
            "No dataset argument supplied."
        )

        print(
            "Using default reference dataset:"
        )

        print(
            f"  {dataset_path}"
        )

    # ------------------------------------------------------
    # RUN AUDIT
    # ------------------------------------------------------

    try:

        result = run_agentic_audit(
            dataset_path
        )

        if result is None:

            sys.exit(1)

        return result

    except KeyboardInterrupt:

        print()
        print(
            "ERROR: Audit process interrupted by user."
        )

        sys.exit(1)

    except Exception as exc:

        print()
        print_separator()

        print(
            "ERROR: AUDIT WORKFLOW FAILED"
        )

        print_separator()

        print(
            f"Error: {exc}"
        )

        print()
        print(
            "Check the traceback below for details."
        )

        print_separator()

        raise


# ==========================================================
# RUN APPLICATION
# ==========================================================

if __name__ == "__main__":

    main()