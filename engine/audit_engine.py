# -*- coding: utf-8 -*-
"""
AUDIT ENGINE
Risk Assessment & Automated Audit Reporting System
for Retail Trading Companies using Agentic AI & ML

Purpose
-------
1. Train the ML component ONCE using the reference/training dataset.
2. Save the fitted preprocessing objects and Isolation Forest model.
3. Accept any NEW Excel dataset with the required compatible schema.
4. Apply the SAME preprocessing, frozen ML model and deterministic CA rules.
5. Return validated audit results to the Agentic AI/report layer.

Important
---------
- Gemini is NOT required for this engine.
- The ML model is NOT retrained when auditing a new uploaded dataset.
- BR-009, BR-011 and BR-012 are intentionally inactive, matching the
  validated project pipeline.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Dict, List, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


RANDOM_STATE = 42
TEST_SIZE = 0.20

# Validated Isolation Forest configuration from the project pipeline.
MODEL_PARAMS = {
    "contamination": 0.15,
    "max_features": 1.0,
    "max_samples": 1.0,
    "n_estimators": 300,
}

ML_HIGH_RISK_THRESHOLD = 80.0
EWB_THRESHOLD = 50000
BR004_STOCK_DELTA_THRESHOLD = 5.0
BR006_TOLERANCE = 0.01

ACTIVE_RULES = [
    "BR001",
    "BR002",
    "BR003",
    "BR004",
    "BR005",
    "BR006",
    "BR007",
    "BR008",
    "BR010",
    "BR013",
    "BR014",
    "BR015",
    "BR016",
    "BR017",
]

INACTIVE_RULES = ["BR009", "BR011", "BR012"]


# ---------------------------------------------------------------------
# ML FEATURE SET
# Exact feature set used by the validated pipeline.
# ---------------------------------------------------------------------

ML_FEATURES = [
    "Payment_Days_Taken",
    "Financial_Year",
    "Quantity",
    "Warehouse_Stock_Qty",
    "Unit_Price",
    "Discount",
    "Base_Amount",
    "GST_Rate",
    "GST_Amount",
    "Total_Invoice_Value",
    "Vendor_Day_Cash_Total",

    "Is_Manual_Entry",
    "Supervisor_Signoff",
    "Written_Agreement_MSME",
    "Weekend_Transaction",
    "Weekend_Justification_Provided",
    "CFO_Approval_Obtained",

    "Approval_Pending_Flag",
    "Clean_Approval_Turnaround_Hours",
    "Approval_Over_48H_Flag",

    "ITC_Claimed_Amount",
    "GSTR2B_Reflected_Amount",
    "ITC_Mismatch_Amount",

    "Vendor_FY_Cumulative_Purchase",
    "TDS_Applicable",
    "TDS_Required_Amount",
    "TDS_Deducted_Flag",
    "TDS_Compliance_Mismatch",

    "CGST_Entered",
    "SGST_Entered",
    "IGST_Entered",

    "Supplier_State_Code",

    "EWB_Missing_Flag",
    "EWB_Not_Required_Flag",
    "Base_Amount_Mismatch_Flag",
    "GST_Amount_Mismatch_Flag",
    "Base_Amount_Mismatch_Ratio",
    "GST_Amount_Mismatch_Ratio",

    "Order_Month",
    "Order_DayOfWeek",
    "Order_Day",
    "Order_to_Ship_Days",
    "Ship_to_Payment_Days",
    "Submission_Hour",
    "Submission_DayOfWeek",
    "Decision_Hour",
]


# ---------------------------------------------------------------------
# RAW COLUMNS REQUIRED to create the ML features and active rules.
# ---------------------------------------------------------------------

REQUIRED_COLUMNS = [
    # ML source columns
    "Payment_Days_Taken",
    "Financial_Year",
    "Quantity",
    "Warehouse_Stock_Qty",
    "Unit_Price",
    "Discount",
    "Base_Amount",
    "GST_Rate",
    "GST_Amount",
    "Total_Invoice_Value",
    "Vendor_Day_Cash_Total",
    "Is_Manual_Entry",
    "Supervisor_Signoff",
    "Written_Agreement_MSME",
    "Weekend_Transaction",
    "Weekend_Justification_Provided",
    "CFO_Approval_Obtained",
    "Approval_Status",
    "Approval_Turnaround_Hours",
    "ITC_Claimed_Amount",
    "GSTR2B_Reflected_Amount",
    "ITC_Mismatch_Amount",
    "Vendor_FY_Cumulative_Purchase",
    "TDS_Applicable",
    "TDS_Required_Amount",
    "TDS_Deducted_Flag",
    "CGST_Entered",
    "SGST_Entered",
    "IGST_Entered",
    "Supplier_State_Code",
    "EWB_Number",
    "Order_Date",
    "Ship_Date",
    "Payment_Date",
    "Submission_Timestamp",
    "Decision_Timestamp",

    # CA rule source columns
    "Vendor_ID",
    "GSTIN",
    "Vendor_GST_Filing_Status",
    "Vendor_MSME_Status",
    "HSN_Validation_Status",
    "Tax_Type_Validation",
]


# ---------------------------------------------------------------------
# MODEL ARTIFACTS
# ---------------------------------------------------------------------

DEFAULT_MODEL_DIR = Path("models")


class AuditEngineError(Exception):
    """Expected audit-engine error."""


class DatasetSchemaError(AuditEngineError):
    """Uploaded dataset does not satisfy the required schema."""


def _artifact_paths(model_dir: Path) -> Dict[str, Path]:
    model_dir.mkdir(parents=True, exist_ok=True)
    return {
        "imputer": model_dir / "audit_imputer.joblib",
        "scaler": model_dir / "audit_scaler.joblib",
        "model": model_dir / "audit_isolation_forest.joblib",
        "metadata": model_dir / "audit_engine_metadata.json",
    }


# ---------------------------------------------------------------------
# DATA LOADING / SCHEMA VALIDATION
# ---------------------------------------------------------------------

def load_excel(path: str | Path) -> pd.DataFrame:
    """
    Load the Dataset sheet when present.
    Otherwise use the first worksheet.

    This makes the frontend tolerant of workbook sheet naming while
    keeping the required column schema strict.
    """
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(f"Excel file not found: {path}")

    if path.suffix.lower() not in {".xlsx", ".xls"}:
        raise DatasetSchemaError(
            "Unsupported file type. Please upload an Excel .xlsx or .xls file."
        )

    workbook = pd.ExcelFile(path)

    if "Dataset" in workbook.sheet_names:
        sheet = "Dataset"
    else:
        sheet = workbook.sheet_names[0]

    df = pd.read_excel(path, sheet_name=sheet)

    if df.empty:
        raise DatasetSchemaError("The uploaded worksheet contains no records.")

    # Normalize only surrounding whitespace in column names.
    df.columns = [str(c).strip() for c in df.columns]

    return df


def validate_schema(df: pd.DataFrame) -> None:
    """Reject incompatible datasets before ML/rule processing."""
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]

    if missing:
        message = (
            "Dataset schema is incompatible with the Retail Trading "
            "Audit Engine.\nMissing required columns:\n- "
            + "\n- ".join(missing)
        )
        raise DatasetSchemaError(message)


# ---------------------------------------------------------------------
# FEATURE ENGINEERING
# ---------------------------------------------------------------------

def _to_datetime_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    for column in [
        "Order_Date",
        "Ship_Date",
        "Payment_Date",
        "Submission_Timestamp",
        "Decision_Timestamp",
    ]:
        df[column] = pd.to_datetime(df[column], errors="coerce")

    return df


def build_engineered_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Reproduce the feature-engineering methodology used by the
    validated ML pipeline.

    The function never uses the target/reference label.
    """
    df = _to_datetime_columns(df)

    # Financial consistency calculations.
    df["Expected_Gross_Amount"] = (
        pd.to_numeric(df["Unit_Price"], errors="coerce")
        * pd.to_numeric(df["Quantity"], errors="coerce")
    )

    df["Expected_Base_Amount"] = (
        df["Expected_Gross_Amount"]
        * (1 - pd.to_numeric(df["Discount"], errors="coerce"))
    )

    df["Base_Amount_Difference"] = (
        pd.to_numeric(df["Base_Amount"], errors="coerce")
        - df["Expected_Base_Amount"]
    ).abs()

    df["Expected_GST_Amount"] = (
        pd.to_numeric(df["Base_Amount"], errors="coerce")
        * pd.to_numeric(df["GST_Rate"], errors="coerce")
    )

    df["GST_Amount_Difference"] = (
        pd.to_numeric(df["GST_Amount"], errors="coerce")
        - df["Expected_GST_Amount"]
    ).abs()

    # Audit indicators.
    df["EWB_Missing_Flag"] = (
        df["EWB_Number"]
        .astype(str)
        .str.strip()
        .str.upper()
        .eq("MISSING")
        .astype(int)
    )

    df["EWB_Not_Required_Flag"] = (
        df["EWB_Number"]
        .astype(str)
        .str.strip()
        .str.upper()
        .eq("NOT_REQUIRED")
        .astype(int)
    )

    df["TDS_Compliance_Mismatch"] = (
        (pd.to_numeric(df["TDS_Applicable"], errors="coerce") == 1)
        & (pd.to_numeric(df["TDS_Deducted_Flag"], errors="coerce") == 0)
    ).astype(int)

    df["Approval_Pending_Flag"] = (
        df["Approval_Status"]
        .astype(str)
        .str.strip()
        .str.lower()
        .eq("pending")
        .astype(int)
    )

    df["Clean_Approval_Turnaround_Hours"] = np.where(
        df["Approval_Pending_Flag"] == 1,
        np.nan,
        pd.to_numeric(df["Approval_Turnaround_Hours"], errors="coerce"),
    )

    df["Base_Amount_Mismatch_Flag"] = (
        df["Base_Amount_Difference"] > 1
    ).astype(int)

    df["GST_Amount_Mismatch_Flag"] = (
        df["GST_Amount_Difference"] > 1
    ).astype(int)

    # Time features.
    df["Order_Month"] = df["Order_Date"].dt.month
    df["Order_DayOfWeek"] = df["Order_Date"].dt.dayofweek
    df["Order_Day"] = df["Order_Date"].dt.day

    df["Order_to_Ship_Days"] = (
        df["Ship_Date"] - df["Order_Date"]
    ).dt.days

    df["Ship_to_Payment_Days"] = (
        df["Payment_Date"] - df["Ship_Date"]
    ).dt.days

    df["Submission_Hour"] = df["Submission_Timestamp"].dt.hour
    df["Submission_DayOfWeek"] = (
        df["Submission_Timestamp"].dt.dayofweek
    )

    df["Decision_Hour"] = np.where(
        df["Approval_Pending_Flag"] == 0,
        df["Decision_Timestamp"].dt.hour,
        np.nan,
    )

    df["Approval_Over_48H_Flag"] = (
        df["Clean_Approval_Turnaround_Hours"] > 48
    ).fillna(False).astype(int)

    # Financial mismatch ratios.
    df["Base_Amount_Mismatch_Ratio"] = np.where(
        df["Expected_Base_Amount"] > 0,
        df["Base_Amount_Difference"]
        / df["Expected_Base_Amount"],
        0,
    )

    df["GST_Amount_Mismatch_Ratio"] = np.where(
        df["Expected_GST_Amount"] > 0,
        df["GST_Amount_Difference"]
        / df["Expected_GST_Amount"],
        0,
    )

    return df


def prepare_ml_input(df: pd.DataFrame) -> pd.DataFrame:
    """Return ML features in the exact expected order."""
    missing = [c for c in ML_FEATURES if c not in df.columns]

    if missing:
        raise DatasetSchemaError(
            "Unable to construct ML input. Missing engineered/source fields:\n- "
            + "\n- ".join(missing)
        )

    X = df[ML_FEATURES].copy()

    # The validated pipeline uses median imputation, so all ML inputs
    # must be numeric at this point.
    for column in X.columns:
        X[column] = pd.to_numeric(X[column], errors="coerce")

    return X


# ---------------------------------------------------------------------
# TRAINING
# ---------------------------------------------------------------------

def train_reference_model(
    training_file: str | Path,
    model_dir: str | Path = DEFAULT_MODEL_DIR,
) -> Dict:
    """
    Train the reference model ONCE.

    80% of the reference dataset is used for model fitting.
    20% is retained only for reference validation statistics.
    """
    model_dir = Path(model_dir)
    paths = _artifact_paths(model_dir)

    df = load_excel(training_file)
    validate_schema(df)

    df = build_engineered_features(df)
    X = prepare_ml_input(df)

    # Preserve the validated project split.
    X_train, X_test = train_test_split(
        X,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
    )

    imputer = SimpleImputer(strategy="median")
    X_train_imputed = imputer.fit_transform(X_train)
    X_test_imputed = imputer.transform(X_test)

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train_imputed)
    X_test_scaled = scaler.transform(X_test_imputed)

    model = IsolationForest(
        random_state=RANDOM_STATE,
        n_jobs=-1,
        **MODEL_PARAMS,
    )
    model.fit(X_train_scaled)

    # Save the complete reusable ML pipeline components.
    joblib.dump(imputer, paths["imputer"])
    joblib.dump(scaler, paths["scaler"])
    joblib.dump(model, paths["model"])

    metadata = {
        "engine_version": "1.0",
        "trained_from": str(Path(training_file).name),
        "training_population": int(len(df)),
        "development_population": int(len(X_train)),
        "reference_test_population": int(len(X_test)),
        "test_size": TEST_SIZE,
        "random_state": RANDOM_STATE,
        "model": "Isolation Forest",
        "model_parameters": MODEL_PARAMS,
        "ml_features": ML_FEATURES,
        "active_rules": ACTIVE_RULES,
        "inactive_rules": INACTIVE_RULES,
        "ml_high_risk_threshold": ML_HIGH_RISK_THRESHOLD,
        "ewb_threshold": EWB_THRESHOLD,
        "br004_stock_delta_threshold": BR004_STOCK_DELTA_THRESHOLD,
        "br006_tolerance": BR006_TOLERANCE,
        "note": (
            "Model and preprocessing objects are frozen after reference "
            "training. New audit datasets are transformed using these "
            "saved objects and are not used to retrain the model."
        ),
    }

    paths["metadata"].write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8",
    )

    return metadata


def load_model_artifacts(
    model_dir: str | Path = DEFAULT_MODEL_DIR,
):
    model_dir = Path(model_dir)
    paths = _artifact_paths(model_dir)

    missing = [str(p) for p in paths.values() if not p.exists()]

    if missing:
        raise AuditEngineError(
            "Frozen audit model artifacts are missing. "
            "Run training once with the reference dataset first.\n"
            + "\n".join(missing)
        )

    imputer = joblib.load(paths["imputer"])
    scaler = joblib.load(paths["scaler"])
    model = joblib.load(paths["model"])

    metadata = json.loads(
        paths["metadata"].read_text(encoding="utf-8")
    )

    return imputer, scaler, model, metadata


# ---------------------------------------------------------------------
# ML SCORING
# ---------------------------------------------------------------------

def score_with_frozen_model(
    df: pd.DataFrame,
    imputer,
    scaler,
    model,
) -> pd.DataFrame:
    """
    Score a new dataset without fitting/retraining.

    The original project converts anomaly severity into a 0-100
    percentile Risk_Score. We preserve that behavior for compatibility.
    """
    X = prepare_ml_input(df)

    X_imputed = imputer.transform(X)
    X_scaled = scaler.transform(X_imputed)

    decision_scores = model.decision_function(X_scaled)

    # Isolation Forest: lower decision score = more anomalous.
    severity = -decision_scores

    # Preserve the project's 0-100 percentile risk-score method.
    risk_score = (
        pd.Series(severity, index=df.index)
        .rank(pct=True)
        * 100
    ).round(2)

    output = pd.DataFrame(index=df.index)
    output["Risk_Score"] = risk_score
    output["ML_Risk_Category"] = np.where(
        output["Risk_Score"] >= ML_HIGH_RISK_THRESHOLD,
        "High",
        "Normal",
    )

    return output


# ---------------------------------------------------------------------
# GSTIN VALIDATION
# ---------------------------------------------------------------------

def validate_gstin_format(gstin) -> bool:
    if pd.isna(gstin):
        return False

    value = str(gstin).strip().upper()

    pattern = (
        r"^[0-9]{2}"
        r"[A-Z]{5}"
        r"[0-9]{4}"
        r"[A-Z]"
        r"[A-Z0-9]"
        r"Z"
        r"[A-Z0-9]$"
    )

    return bool(re.fullmatch(pattern, value))


# ---------------------------------------------------------------------
# CA RULES
# ---------------------------------------------------------------------

def apply_ca_rules(
    df: pd.DataFrame,
    ml_output: pd.DataFrame,
) -> pd.DataFrame:
    """
    Apply the 14 active deterministic CA rules.

    Every rule produces:
      - Status
      - Severity
      - Audit_Evidence
      - Action

    BR-009, BR-011 and BR-012 are intentionally inactive.
    """
    result = df.copy()

    # Ensure ML score is attached.
    result["Risk_Score"] = ml_output["Risk_Score"].values
    result["ML_Risk_Category"] = ml_output["ML_Risk_Category"].values

    # ==============================================================
    # BR-001 — HIGH VALUE / E-WAY BILL
    # ==============================================================

    ewb_missing_values = {
        "MISSING",
        "",
        "N/A",
        "NA",
        "NONE",
        "NULL",
        "NAN",
    }

    ewb_missing = (
        result["EWB_Number"]
        .isna()
        | result["EWB_Number"]
        .astype(str)
        .str.strip()
        .str.upper()
        .isin(ewb_missing_values)
    )

    high_value = (
        pd.to_numeric(result["Total_Invoice_Value"], errors="coerce")
        > EWB_THRESHOLD
    )

    result["BR001_Status"] = "PASS"
    result.loc[
        result["Total_Invoice_Value"].isna(),
        "BR001_Status",
    ] = "NOT_EVALUABLE"

    result.loc[
        high_value & ewb_missing,
        "BR001_Status",
    ] = "FAIL"

    result["BR001_Severity"] = "Critical"
    result["BR001_Audit_Evidence"] = ""
    result.loc[
        result["BR001_Status"] == "FAIL",
        "BR001_Audit_Evidence",
    ] = (
        "Invoice value exceeds ₹50,000 and E-Way Bill is missing."
    )
    result.loc[
        result["BR001_Status"] == "NOT_EVALUABLE",
        "BR001_Audit_Evidence",
    ] = (
        "Invoice value is unavailable; BR-001 cannot be evaluated."
    )

    result["BR001_Action"] = "No BR-001 violation."
    result.loc[
        result["BR001_Status"] == "FAIL",
        "BR001_Action",
    ] = (
        "Verify E-Way Bill documentation before transaction "
        "movement/processing."
    )
    result.loc[
        result["BR001_Status"] == "NOT_EVALUABLE",
        "BR001_Action",
    ] = "Verify the source transaction records."

    # ==============================================================
    # BR-002 — MANUAL ENTRY WITHOUT SUPERVISOR SIGNOFF
    # ==============================================================

    manual_entry = (
        pd.to_numeric(result["Is_Manual_Entry"], errors="coerce") == 1
    )
    no_signoff = (
        pd.to_numeric(result["Supervisor_Signoff"], errors="coerce") == 0
    )

    result["BR002_Manual_Entry"] = manual_entry
    result["BR002_No_Supervisor_Signoff"] = no_signoff

    result["BR002_Status"] = np.where(
        manual_entry & no_signoff,
        "FAIL",
        "PASS",
    )
    result["BR002_Severity"] = "High"
    result["BR002_Audit_Evidence"] = ""
    result.loc[
        result["BR002_Status"] == "FAIL",
        "BR002_Audit_Evidence",
    ] = (
        "Transaction was entered manually without recorded "
        "supervisor signoff."
    )
    result["BR002_Action"] = "No BR-002 violation."
    result.loc[
        result["BR002_Status"] == "FAIL",
        "BR002_Action",
    ] = (
        "Verify the transaction and confirm the required "
        "supervisor authorization."
    )

    # ==============================================================
    # BR-003 — DUPLICATE TRANSACTION DETECTION
    # ==============================================================

    result["BR003_Transaction_Date"] = pd.to_datetime(
        result["Order_Date"],
        errors="coerce",
    )

    # The validated pipeline sorts by Vendor + Base Amount + date,
    # then compares each transaction with the previous matching record.
    sorted_idx = (
        result.sort_values(
            by=[
                "Vendor_ID",
                "Base_Amount",
                "BR003_Transaction_Date",
            ],
            kind="mergesort",
        )
        .index
    )

    temp = result.loc[sorted_idx, [
        "Vendor_ID",
        "Base_Amount",
        "BR003_Transaction_Date",
    ]].copy()

    temp["BR003_Previous_Date"] = (
        temp.groupby(
            ["Vendor_ID", "Base_Amount"]
        )["BR003_Transaction_Date"].shift(1)
    )

    temp["BR003_Hours_From_Previous"] = (
        (
            temp["BR003_Transaction_Date"]
            - temp["BR003_Previous_Date"]
        ).dt.total_seconds() / 3600
    )

    temp["BR003_Duplicate"] = (
        temp["BR003_Hours_From_Previous"].notna()
        & (temp["BR003_Hours_From_Previous"] <= 24)
        & (temp["BR003_Hours_From_Previous"] >= 0)
    )

    # BR003_Previous_Date contains timestamps/NaT, so it must be
    # initialized as object dtype before assigning the datetime series.
    # Initializing with np.nan creates float64 and causes pandas to reject
    # a later DatetimeArray assignment.
    result["BR003_Previous_Date"] = pd.Series(
        [pd.NaT] * len(result),
        index=result.index,
        dtype="object",
    )
    result["BR003_Hours_From_Previous"] = pd.Series(
        np.nan,
        index=result.index,
        dtype="float64",
    )
    result["BR003_Duplicate"] = pd.Series(
        False,
        index=result.index,
        dtype="bool",
    )

    result.loc[
        temp.index,
        "BR003_Previous_Date",
    ] = temp["BR003_Previous_Date"]

    result.loc[
        temp.index,
        "BR003_Hours_From_Previous",
    ] = temp["BR003_Hours_From_Previous"]

    result.loc[
        temp.index,
        "BR003_Duplicate",
    ] = temp["BR003_Duplicate"]

    result["BR003_Duplicate"] = (
        result["BR003_Duplicate"].fillna(False).astype(bool)
    )

    result["BR003_Status"] = np.where(
        result["BR003_Duplicate"],
        "FAIL",
        "PASS",
    )
    result["BR003_Severity"] = "High"
    result["BR003_Audit_Evidence"] = ""
    result.loc[
        result["BR003_Status"] == "FAIL",
        "BR003_Audit_Evidence",
    ] = (
        "Same vendor and same transaction amount detected within 24 hours."
    )
    result["BR003_Action"] = "No BR-003 violation."
    result.loc[
        result["BR003_Status"] == "FAIL",
        "BR003_Action",
    ] = (
        "Cross-verify the transaction in ERP and confirm that "
        "it is not a duplicate."
    )

    # ==============================================================
    # BR-004 — STOCK RECONCILIATION
    # ==============================================================

    quantity = pd.to_numeric(result["Quantity"], errors="coerce")
    warehouse_stock = pd.to_numeric(
        result["Warehouse_Stock_Qty"],
        errors="coerce",
    )

    result["BR004_Stock_Difference"] = (
        quantity - warehouse_stock
    ).abs()

    result["BR004_Stock_Delta_Percentage"] = 0.0

    non_zero_stock = warehouse_stock != 0

    result.loc[
        non_zero_stock,
        "BR004_Stock_Delta_Percentage",
    ] = (
        result.loc[
            non_zero_stock,
            "BR004_Stock_Difference",
        ]
        / warehouse_stock.loc[non_zero_stock].abs()
    ) * 100

    zero_stock_with_quantity = (
        (warehouse_stock == 0)
        & (quantity != 0)
    )

    result.loc[
        zero_stock_with_quantity,
        "BR004_Stock_Delta_Percentage",
    ] = np.inf

    result["BR004_Mismatch"] = (
        result["BR004_Stock_Delta_Percentage"]
        > BR004_STOCK_DELTA_THRESHOLD
    )

    result["BR004_Status"] = np.where(
        result["BR004_Mismatch"],
        "FAIL",
        "PASS",
    )
    result["BR004_Severity"] = "Medium"
    result["BR004_Audit_Evidence"] = ""
    result.loc[
        result["BR004_Status"] == "FAIL",
        "BR004_Audit_Evidence",
    ] = (
        "Transaction quantity differs from warehouse stock by more "
        "than 5%."
    )
    result["BR004_Action"] = "No BR-004 violation."
    result.loc[
        result["BR004_Status"] == "FAIL",
        "BR004_Action",
    ] = (
        "Perform warehouse stock reconciliation and investigate "
        "the quantity mismatch."
    )

    # ==============================================================
    # BR-005 — WEEKEND TRANSACTION WITHOUT JUSTIFICATION
    # ==============================================================

    weekend = (
        pd.to_numeric(result["Weekend_Transaction"], errors="coerce") == 1
    )
    no_justification = (
        pd.to_numeric(
            result["Weekend_Justification_Provided"],
            errors="coerce",
        ) == 0
    )

    result["BR005_Weekend_Transaction"] = weekend
    result["BR005_No_Justification"] = no_justification

    result["BR005_Status"] = np.where(
        weekend & no_justification,
        "FAIL",
        "PASS",
    )
    result["BR005_Severity"] = "Medium"
    result["BR005_Audit_Evidence"] = ""
    result.loc[
        result["BR005_Status"] == "FAIL",
        "BR005_Audit_Evidence",
    ] = (
        "Transaction occurred on a weekend without a recorded "
        "justification."
    )
    result["BR005_Action"] = "No BR-005 violation."
    result.loc[
        result["BR005_Status"] == "FAIL",
        "BR005_Action",
    ] = (
        "Verify the business justification and supporting "
        "authorization for the weekend transaction."
    )

    # ==============================================================
    # BR-006 — GST COMPLIANCE
    # ==============================================================

    base_amount = pd.to_numeric(
        result["Base_Amount"],
        errors="coerce",
    )
    gst_rate = pd.to_numeric(
        result["GST_Rate"],
        errors="coerce",
    )
    gst_amount = pd.to_numeric(
        result["GST_Amount"],
        errors="coerce",
    )

    result["BR006_Expected_GST_Amount"] = (
        base_amount * gst_rate
    )

    result["BR006_GST_Difference"] = (
        gst_amount
        - result["BR006_Expected_GST_Amount"]
    ).abs()

    result["BR006_Mismatch"] = (
        result["BR006_GST_Difference"] > BR006_TOLERANCE
    )

    result["BR006_Status"] = np.where(
        result["BR006_Mismatch"],
        "FAIL",
        "PASS",
    )
    result["BR006_Severity"] = "Critical"
    result["BR006_Audit_Evidence"] = ""
    result.loc[
        result["BR006_Status"] == "FAIL",
        "BR006_Audit_Evidence",
    ] = (
        "Entered GST amount does not match the expected GST "
        "calculated from Base Amount and GST Rate."
    )
    result["BR006_Action"] = "No BR-006 violation."
    result.loc[
        result["BR006_Status"] == "FAIL",
        "BR006_Action",
    ] = (
        "Verify the applicable GST rate and correct the GST "
        "amount before processing."
    )

    # ==============================================================
    # BR-007 — VENDOR / GSTIN VERIFICATION
    # ==============================================================

    result["BR007_Vendor_Valid"] = (
        result["Vendor_ID"].notna()
        & result["Vendor_ID"]
        .astype(str)
        .str.strip()
        .ne("")
    )

    result["BR007_GSTIN_Valid"] = (
        result["GSTIN"].apply(validate_gstin_format)
    )

    gstin_state_code = (
        result["GSTIN"]
        .astype(str)
        .str.strip()
        .str[:2]
    )

    supplier_state_code = (
        result["Supplier_State_Code"]
        .astype(str)
        .str.strip()
        .str.zfill(2)
    )

    result["BR007_State_Code_Match"] = (
        gstin_state_code == supplier_state_code
    )

    result["BR007_Filing_Compliant"] = (
        result["Vendor_GST_Filing_Status"]
        .astype(str)
        .str.strip()
        .str.lower()
        .eq("filed")
    )

    result["BR007_Status"] = "PASS"

    br007_fail = ~(
        result["BR007_Vendor_Valid"]
        & result["BR007_GSTIN_Valid"]
        & result["BR007_State_Code_Match"]
        & result["BR007_Filing_Compliant"]
    )

    result.loc[
        br007_fail,
        "BR007_Status",
    ] = "FAIL"

    result["BR007_Severity"] = "High"
    result["BR007_Audit_Evidence"] = ""
    result.loc[
        result["BR007_Status"] == "FAIL",
        "BR007_Audit_Evidence",
    ] = (
        "Vendor/GSTIN verification failed due to missing vendor "
        "identifier, invalid GSTIN format, GSTIN state-code mismatch, "
        "or non-compliant GST return-filing status."
    )
    result["BR007_Action"] = "No BR-007 violation."
    result.loc[
        result["BR007_Status"] == "FAIL",
        "BR007_Action",
    ] = (
        "Verify vendor details, GSTIN validity, state-code match, "
        "and GST return-filing compliance before processing."
    )

    # ==============================================================
    # BR-008 — ML RISK SCORE
    # ==============================================================

    ml_high = result["Risk_Score"] >= ML_HIGH_RISK_THRESHOLD

    result["BR008_Status"] = np.where(
        ml_high,
        "FAIL",
        "PASS",
    )
    result["BR008_Severity"] = np.where(
        ml_high,
        "Critical",
        "Low",
    )
    result["BR008_Audit_Evidence"] = ""
    result.loc[
        ml_high,
        "BR008_Audit_Evidence",
    ] = (
        "ML anomaly risk score is at or above the high-risk "
        "threshold of 80."
    )
    result["BR008_Action"] = (
        "No BR-008 ML risk escalation."
    )
    result.loc[
        ml_high,
        "BR008_Action",
    ] = (
        "Prioritize the transaction for detailed audit review "
        "based on elevated ML anomaly risk."
    )

    # ==============================================================
    # BR-010 — DISCOUNT CAP
    # ==============================================================

    discount = pd.to_numeric(
        result["Discount"],
        errors="coerce",
    )

    # Match the validated pipeline's automatic representation check.
    discount_max = discount.max()

    if pd.notna(discount_max) and discount_max <= 1:
        discount_threshold = 0.30
    else:
        discount_threshold = 30

    high_discount = discount > discount_threshold
    cfo_approved = (
        pd.to_numeric(
            result["CFO_Approval_Obtained"],
            errors="coerce",
        ) == 1
    )

    result["BR010_High_Discount"] = high_discount
    result["BR010_CFO_Approved"] = cfo_approved

    result["BR010_Status"] = np.where(
        high_discount & (~cfo_approved),
        "FAIL",
        "PASS",
    )
    result["BR010_Severity"] = "High"
    result["BR010_Audit_Evidence"] = ""
    result.loc[
        result["BR010_Status"] == "FAIL",
        "BR010_Audit_Evidence",
    ] = (
        "Discount exceeds 30% without recorded CFO approval."
    )
    result["BR010_Action"] = "No BR-010 violation."
    result.loc[
        result["BR010_Status"] == "FAIL",
        "BR010_Action",
    ] = (
        "Place transaction on conditional hold and obtain CFO "
        "approval before processing."
    )

    # ==============================================================
    # BR-013 — TDS COMPLIANCE
    # ==============================================================

    tds_applicable = (
        pd.to_numeric(
            result["TDS_Applicable"],
            errors="coerce",
        ) == 1
    )
    tds_deducted = (
        pd.to_numeric(
            result["TDS_Deducted_Flag"],
            errors="coerce",
        ) == 1
    )
    tds_required = (
        pd.to_numeric(
            result["TDS_Required_Amount"],
            errors="coerce",
        ) > 0
    )

    tds_mismatch = (
        tds_applicable
        & tds_required
        & (~tds_deducted)
    )

    result["BR013_TDS_Applicable"] = tds_applicable
    result["BR013_TDS_Deducted"] = tds_deducted
    result["BR013_TDS_Required"] = tds_required
    result["BR013_TDS_Compliance_Mismatch"] = tds_mismatch

    result["BR013_Status"] = np.where(
        tds_mismatch,
        "FAIL",
        "PASS",
    )
    result["BR013_Severity"] = "High"
    result["BR013_Audit_Evidence"] = ""
    result.loc[
        result["BR013_Status"] == "FAIL",
        "BR013_Audit_Evidence",
    ] = (
        "TDS is applicable and required, but the transaction "
        "does not show recorded TDS deduction."
    )
    result["BR013_Action"] = "No BR-013 violation."
    result.loc[
        result["BR013_Status"] == "FAIL",
        "BR013_Action",
    ] = (
        "Verify TDS applicability, calculate the required TDS, "
        "and confirm that the deduction is recorded."
    )

    # ==============================================================
    # BR-014 — MSME PAYMENT TIMELINESS
    # ==============================================================

    msmE_applicable = (
        result["Vendor_MSME_Status"]
        .astype(str)
        .str.strip()
        .str.lower()
        .isin(["micro", "small"])
    )

    written_agreement = (
        pd.to_numeric(
            result["Written_Agreement_MSME"],
            errors="coerce",
        ) == 1
    )

    result["BR014_MSME_Applicable"] = msmE_applicable
    result["BR014_Written_Agreement"] = written_agreement

    result["BR014_Applicable_Days_Limit"] = np.where(
        written_agreement,
        45,
        15,
    )

    payment_days = pd.to_numeric(
        result["Payment_Days_Taken"],
        errors="coerce",
    )

    result["BR014_Payment_Exceeded"] = (
        payment_days
        > result["BR014_Applicable_Days_Limit"]
    )

    br014_fail = (
        msmE_applicable
        & result["BR014_Payment_Exceeded"]
    )

    result["BR014_Status"] = np.where(
        br014_fail,
        "FAIL",
        "PASS",
    )
    result["BR014_Severity"] = "High"
    result["BR014_Audit_Evidence"] = ""
    result.loc[
        result["BR014_Status"] == "FAIL",
        "BR014_Audit_Evidence",
    ] = (
        "Payment to an eligible Micro/Small MSME vendor exceeded "
        "the applicable statutory payment period."
    )
    result["BR014_Action"] = "No BR-014 violation."
    result.loc[
        result["BR014_Status"] == "FAIL",
        "BR014_Action",
    ] = (
        "Escalate to Finance Head and flag the expense for tax "
        "disallowance until payment compliance is resolved."
    )

    # ==============================================================
    # BR-015 — INPUT TAX CREDIT MISMATCH
    # ==============================================================

    result["BR015_ITC_Claimed"] = pd.to_numeric(
        result["ITC_Claimed_Amount"],
        errors="coerce",
    )
    result["BR015_GSTR2B_Reflected"] = pd.to_numeric(
        result["GSTR2B_Reflected_Amount"],
        errors="coerce",
    )
    result["BR015_Mismatch_Amount"] = pd.to_numeric(
        result["ITC_Mismatch_Amount"],
        errors="coerce",
    )

    br015_fail = result["BR015_Mismatch_Amount"] > 0

    result["BR015_Status"] = np.where(
        br015_fail,
        "FAIL",
        "PASS",
    )
    result["BR015_Severity"] = "Critical"
    result["BR015_Audit_Evidence"] = ""
    result.loc[
        result["BR015_Status"] == "FAIL",
        "BR015_Audit_Evidence",
    ] = (
        "ITC claimed on the purchase invoice does not match the "
        "credit reflected in GSTR-2B."
    )
    result["BR015_Action"] = "No BR-015 violation."
    result.loc[
        result["BR015_Status"] == "FAIL",
        "BR015_Action",
    ] = (
        "Block or hold the ITC claim and reconcile the vendor "
        "return with GSTR-2B before claiming credit."
    )

    # ==============================================================
    # BR-016 — HSN VALIDATION
    # ==============================================================

    hsn_valid = (
        result["HSN_Validation_Status"]
        .astype(str)
        .str.strip()
        .str.lower()
        .eq("valid")
    )

    result["BR016_HSN_Valid"] = hsn_valid
    result["BR016_Status"] = np.where(
        hsn_valid,
        "PASS",
        "FAIL",
    )
    result["BR016_Severity"] = "High"
    result["BR016_Audit_Evidence"] = ""
    result.loc[
        result["BR016_Status"] == "FAIL",
        "BR016_Audit_Evidence",
    ] = (
        "HSN validation failed for the transaction."
    )
    result["BR016_Action"] = "No BR-016 violation."
    result.loc[
        result["BR016_Status"] == "FAIL",
        "BR016_Action",
    ] = (
        "Verify the HSN classification and correct the "
        "transaction before processing."
    )

    # ==============================================================
    # BR-017 — TAX TYPE VALIDATION
    # ==============================================================

    tax_type_valid = (
        result["Tax_Type_Validation"]
        .astype(str)
        .str.strip()
        .str.upper()
        .eq("OK")
    )

    result["BR017_Tax_Type_Valid"] = tax_type_valid
    result["BR017_Status"] = np.where(
        tax_type_valid,
        "PASS",
        "FAIL",
    )
    result["BR017_Severity"] = "High"
    result["BR017_Audit_Evidence"] = ""
    result.loc[
        result["BR017_Status"] == "FAIL",
        "BR017_Audit_Evidence",
    ] = (
        "Tax type validation failed for the transaction."
    )
    result["BR017_Action"] = "No BR-017 violation."
    result.loc[
        result["BR017_Status"] == "FAIL",
        "BR017_Action",
    ] = (
        "Verify the applicable tax type and correct the tax "
        "treatment before processing."
    )

    # --------------------------------------------------------------
    # FINAL INTEGRATED STATUS
    # --------------------------------------------------------------

    status_columns = [f"{rule}_Status" for rule in ACTIVE_RULES]

    # NOT_EVALUABLE is deliberately not counted as a violation.
    result["CA_Rule_Violation_Count"] = 0

    for column in status_columns:
        result["CA_Rule_Violation_Count"] += (
            result[column] == "FAIL"
        ).astype(int)

    result["CA_Overall_Status"] = np.where(
        result["CA_Rule_Violation_Count"] > 0,
        "FAIL",
        "PASS",
    )

    result["Integrated_Risk_Status"] = np.where(
        (result["Risk_Score"] >= ML_HIGH_RISK_THRESHOLD)
        | (result["CA_Rule_Violation_Count"] > 0),
        "HIGH",
        "LOW",
    )

    result["Audit_Priority"] = np.where(
        result["Integrated_Risk_Status"] == "HIGH",
        "Review",
        "Routine",
    )

    # Convenience alias used by report/agent layers.
    result["Final_Risk_Prediction"] = result[
        "Integrated_Risk_Status"
    ]

    return result


# ---------------------------------------------------------------------
# SUMMARY / FINDINGS
# ---------------------------------------------------------------------

def build_summary(result: pd.DataFrame) -> Dict:
    rule_counts = {}

    for rule in ACTIVE_RULES:
        status_col = f"{rule}_Status"
        rule_counts[rule] = int(
            (result[status_col] == "FAIL").sum()
        )

    high_risk_count = int(
        (result["Integrated_Risk_Status"] == "HIGH").sum()
    )

    low_risk_count = int(
        (result["Integrated_Risk_Status"] == "LOW").sum()
    )

    ca_fail_count = int(
        (result["CA_Overall_Status"] == "FAIL").sum()
    )

    ca_pass_count = int(
        (result["CA_Overall_Status"] == "PASS").sum()
    )

    ml_high_count = int(
        (result["ML_Risk_Category"] == "High").sum()
    )

    ml_normal_count = int(
        (result["ML_Risk_Category"] == "Normal").sum()
    )

    return {
        "total_population": int(len(result)),
        "ca_fail_transactions": ca_fail_count,
        "ca_pass_transactions": ca_pass_count,
        "integrated_high_risk_transactions": high_risk_count,
        "integrated_low_risk_transactions": low_risk_count,
        "ml_high_risk_transactions": ml_high_count,
        "ml_normal_risk_transactions": ml_normal_count,
        "transactions_with_ca_violations": int(
            (result["CA_Rule_Violation_Count"] > 0).sum()
        ),
        "transactions_without_ca_violations": int(
            (result["CA_Rule_Violation_Count"] == 0).sum()
        ),
        "total_individual_ca_rule_violations": int(
            result["CA_Rule_Violation_Count"].sum()
        ),
        "average_ml_risk_score": round(
            float(result["Risk_Score"].mean()),
            2,
        ),
        "rule_fail_counts": rule_counts,
        "active_rules": ACTIVE_RULES,
        "inactive_rules": INACTIVE_RULES,
    }


def build_findings(result: pd.DataFrame) -> List[Dict]:
    """
    Convert transaction-level rule failures into report-ready findings.

    This is deterministic. It does not use Gemini.
    """
    findings = []

    severity_rank = {
        "Critical": 4,
        "High": 3,
        "Medium": 2,
        "Low": 1,
    }

    for rule in ACTIVE_RULES:
        status_col = f"{rule}_Status"
        severity_col = f"{rule}_Severity"
        evidence_col = f"{rule}_Audit_Evidence"
        action_col = f"{rule}_Action"

        failures = result[status_col] == "FAIL"
        count = int(failures.sum())

        if count == 0:
            continue

        severity_series = (
            result.loc[failures, severity_col]
            .astype(str)
            .value_counts()
        )

        if len(severity_series):
            severity = max(
                severity_series.index,
                key=lambda x: severity_rank.get(x, 0),
            )
        else:
            severity = "High"

        evidence = (
            result.loc[failures, evidence_col]
            .dropna()
            .astype(str)
        )

        action = (
            result.loc[failures, action_col]
            .dropna()
            .astype(str)
        )

        findings.append({
            "Finding_ID": f"F-{len(findings) + 1:03d}",
            "Rule": rule,
            "Severity": severity,
            "Affected_Transactions": count,
            "Affected_Percentage": round(
                count / len(result) * 100,
                2,
            ),
            "Audit_Significance": (
                evidence.mode().iloc[0]
                if not evidence.empty
                else f"{rule} control exception identified."
            ),
            "Recommended_Action": (
                action.mode().iloc[0]
                if not action.empty
                else f"Review transactions affected by {rule}."
            ),
        })

    findings.sort(
        key=lambda x: (
            severity_rank.get(x["Severity"], 0),
            x["Affected_Transactions"],
        ),
        reverse=True,
    )

    # Reassign IDs after sorting.
    for i, finding in enumerate(findings, start=1):
        finding["Finding_ID"] = f"F-{i:03d}"

    return findings


# ---------------------------------------------------------------------
# COMPLETE AUDIT ENTRY POINT
# ---------------------------------------------------------------------

def run_audit(
    input_file: str | Path,
    model_dir: str | Path = DEFAULT_MODEL_DIR,
) -> Dict:
    """
    Main reusable function used by the future frontend.

    It:
      1. loads a new Excel dataset,
      2. validates its schema,
      3. engineers features,
      4. loads the frozen model,
      5. scores the data WITHOUT retraining,
      6. runs the 14 CA rules,
      7. returns report-ready results.
    """
    raw_df = load_excel(input_file)
    validate_schema(raw_df)

    engineered_df = build_engineered_features(raw_df)

    imputer, scaler, model, metadata = load_model_artifacts(
        model_dir
    )

    ml_output = score_with_frozen_model(
        engineered_df,
        imputer,
        scaler,
        model,
    )

    result = apply_ca_rules(
        engineered_df,
        ml_output,
    )

    # Stable transaction reference for downstream agents.
    result.insert(
        0,
        "Original_Row_Index",
        np.arange(len(result)),
    )

    summary = build_summary(result)
    findings = build_findings(result)

    return {
        "data": result,
        "summary": summary,
        "findings": findings,
        "metadata": metadata,
        "source_file": Path(input_file).name,
    }


# ---------------------------------------------------------------------
# COMMAND-LINE INTERFACE
# ---------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Reusable Retail Trading Audit Engine"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    train_parser = subparsers.add_parser(
        "train",
        help="Train the reference ML model once.",
    )
    train_parser.add_argument(
        "file",
        help="Reference/training Excel dataset.",
    )
    train_parser.add_argument(
        "--model-dir",
        default=str(DEFAULT_MODEL_DIR),
    )

    audit_parser = subparsers.add_parser(
        "audit",
        help="Audit a new compatible Excel dataset using the frozen model.",
    )
    audit_parser.add_argument(
        "file",
        help="New Excel dataset to audit.",
    )
    audit_parser.add_argument(
        "--model-dir",
        default=str(DEFAULT_MODEL_DIR),
    )
    audit_parser.add_argument(
        "--output",
        default="outputs/audit_engine_results.xlsx",
        help="Excel file for transaction-level results.",
    )

    args = parser.parse_args()

    if args.command == "train":
        print("=" * 80)
        print("REFERENCE MODEL TRAINING")
        print("=" * 80)

        metadata = train_reference_model(
            args.file,
            args.model_dir,
        )

        print("\nOK Reference model trained and frozen.")
        print(
            f"OK Development population: "
            f"{metadata['development_population']}"
        )
        print(
            f"OK Reference test population: "
            f"{metadata['reference_test_population']}"
        )
        print(
            f"OK Model artifacts saved in: "
            f"{args.model_dir}"
        )
        return

    if args.command == "audit":
        print("=" * 80)
        print("NEW DATASET AUDIT")
        print("=" * 80)

        audit = run_audit(
            args.file,
            args.model_dir,
        )

        output_path = Path(args.output)
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        audit["data"].to_excel(
            output_path,
            index=False,
        )

        print(
            f"\nOK Dataset processed: "
            f"{audit['source_file']}"
        )
        print(
            f"OK Transactions analyzed: "
            f"{audit['summary']['total_population']}"
        )
        print(
            f"OK CA FAIL transactions: "
            f"{audit['summary']['ca_fail_transactions']}"
        )
        print(
            f"OK Integrated HIGH risk: "
            f"{audit['summary']['integrated_high_risk_transactions']}"
        )
        print(
            f"OK Findings: "
            f"{len(audit['findings'])}"
        )
        print(
            f"OK Results written to: "
            f"{output_path}"
        )


if __name__ == "__main__":
    main()
