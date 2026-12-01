import pandas as pd
import numpy as np
import random
import string
from datetime import datetime, timedelta
from pathlib import Path


# ============================================================
# CONFIGURATION
# ============================================================

RNG_SEED = 20260911

rng = np.random.default_rng(RNG_SEED)
random.seed(RNG_SEED)

PROJECT_ROOT = Path(__file__).resolve().parent

SOURCE_FILE = (
    PROJECT_ROOT
    / "data"
    / "Retail-Audit-Dataset-and-Rules-India-2026-Updated (1).xlsx"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "unseen_test_dataset.xlsx"
)

N_ROWS = 10100
N_VENDORS = 220
N_PRODUCT_IDS = 500

KARNATAKA_CODE = 29
BUYER_STATE = "Karnataka"


# ============================================================
# CHECK SOURCE FILE
# ============================================================

print("=" * 80)
print("UNSEEN SYNTHETIC DATASET GENERATOR")
print("=" * 80)

print(f"\nSource file:")
print(SOURCE_FILE)

if not SOURCE_FILE.exists():
    raise FileNotFoundError(
        f"\nTraining dataset not found:\n{SOURCE_FILE}\n\n"
        "Make sure the original XLSX file is inside the data folder."
    )

print("OK Source dataset found")


# ============================================================
# LOAD REFERENCE WORKBOOK
# ============================================================

xls = pd.ExcelFile(SOURCE_FILE)

print("\nWorkbook sheets:")
for sheet in xls.sheet_names:
    print(" -", sheet)


# ============================================================
# LOAD HSN MASTER
# ============================================================

if "HSN_Master" not in xls.sheet_names:
    raise ValueError(
        "HSN_Master sheet was not found in the training workbook."
    )

hsn = pd.read_excel(
    xls,
    sheet_name="HSN_Master",
    header=2
)

hsn = hsn.dropna(
    subset=["Category"]
).reset_index(drop=True)

hsn = hsn[
    hsn["Category"].astype(str).str.strip() != "Category"
].reset_index(drop=True)


required_hsn_columns = [
    "Category",
    "Product_Name",
    "Correct_HSN_Code",
    "Applicable_GST_Rate"
]

missing_hsn = [
    col
    for col in required_hsn_columns
    if col not in hsn.columns
]

if missing_hsn:
    raise ValueError(
        f"HSN_Master is missing columns: {missing_hsn}"
    )

print(f"\nOK HSN master loaded: {len(hsn)} rows")


# ============================================================
# LOAD GST STATE CODES
# ============================================================

if "GST_State_Codes" not in xls.sheet_names:
    raise ValueError(
        "GST_State_Codes sheet was not found."
    )

states = pd.read_excel(
    xls,
    sheet_name="GST_State_Codes",
    header=3
)

states = states.dropna(
    subset=["State_Code"]
).reset_index(drop=True)

states = states[
    states["State_Code"].astype(str).str.strip() != "State_Code"
].reset_index(drop=True)

states["State_Code"] = pd.to_numeric(
    states["State_Code"],
    errors="coerce"
)

states = states.dropna(
    subset=["State_Code"]
).copy()

states["State_Code"] = (
    states["State_Code"]
    .astype(int)
)

if "State_Name" not in states.columns:
    raise ValueError(
        "GST_State_Codes must contain State_Name."
    )

STATE_CODES = states["State_Code"].tolist()

STATE_NAME = dict(
    zip(
        states["State_Code"],
        states["State_Name"]
    )
)

print(
    f"OK GST state master loaded: "
    f"{len(STATE_CODES)} states"
)


# ============================================================
# PRODUCT INFORMATION
# ============================================================

CATEGORIES = (
    hsn["Category"]
    .dropna()
    .astype(str)
    .unique()
    .tolist()
)

PRODUCTS_BY_CAT = {
    category:
        hsn[
            hsn["Category"].astype(str) == category
        ].reset_index(drop=True)
    for category in CATEGORIES
}

print(
    f"OK Product categories loaded: "
    f"{len(CATEGORIES)}"
)


# ============================================================
# GSTIN GENERATOR
# ============================================================

def make_gstin(
    state_code,
    malformed=False
):

    letters5 = "".join(
        rng.choice(
            list(string.ascii_uppercase),
            5
        )
    )

    digits4 = "".join(
        rng.choice(
            list(string.digits),
            4
        )
    )

    entity_letter = rng.choice(
        list(string.ascii_uppercase)
    )

    if malformed:

        # Deliberately malformed GSTIN
        return (
            f"{state_code:02d}"
            f"{letters5}"
            f"{digits4}"
            f"{entity_letter}"
            f"XX"
        )

    digit1 = rng.choice(
        list(string.digits)
    )

    checksum = rng.choice(
        list(
            string.ascii_uppercase
            + string.digits
        )
    )

    return (
        f"{state_code:02d}"
        f"{letters5}"
        f"{digits4}"
        f"{entity_letter}"
        f"{digit1}"
        f"Z"
        f"{checksum}"
    )


# ============================================================
# 1. CREATE NEW VENDOR MASTER
# ============================================================

print("\n[1/8] Creating new synthetic vendors...")

vendor_ids = [
    f"VND{1001 + i}"
    for i in range(N_VENDORS)
]

vendor_state_code = rng.choice(
    STATE_CODES,
    size=N_VENDORS
)

vendor_msme_status = rng.choice(
    [
        "Not Registered",
        "Micro",
        "Small",
        "Medium"
    ],
    size=N_VENDORS,
    p=[
        0.40,
        0.28,
        0.18,
        0.14
    ]
)

vendor_filing_status = rng.choice(
    [
        "Filed",
        "Not Filed"
    ],
    size=N_VENDORS,
    p=[
        0.87,
        0.13
    ]
)

vendor_malformed_gstin = (
    rng.random(N_VENDORS)
    < 0.075
)

vendor_master = pd.DataFrame(
    {
        "Vendor_ID":
            vendor_ids,

        "Supplier_State_Code":
            vendor_state_code,

        "Vendor_MSME_Status":
            vendor_msme_status,

        "Vendor_GST_Filing_Status":
            vendor_filing_status,

        "Malformed_GSTIN":
            vendor_malformed_gstin,
    }
)

vendor_master["GSTIN"] = [
    make_gstin(
        state_code,
        malformed
    )
    for state_code, malformed
    in zip(
        vendor_master[
            "Supplier_State_Code"
        ],
        vendor_master[
            "Malformed_GSTIN"
        ]
    )
]

vendor_master = (
    vendor_master
    .set_index("Vendor_ID")
)

print(
    f"OK Created {N_VENDORS} new vendors"
)


# ============================================================
# 2. PRODUCT ID POOL
# ============================================================

print("\n[2/8] Creating new product IDs...")

product_ids_pool = [
    f"PRD{1001 + i}"
    for i in range(N_PRODUCT_IDS)
]

print(
    f"OK Created {N_PRODUCT_IDS} product IDs"
)


# ============================================================
# 3. BASE TRANSACTION ATTRIBUTES
# ============================================================

print("\n[3/8] Generating new transactions...")

n = N_ROWS

row_vendor = rng.choice(
    vendor_ids,
    size=n
)

row_category = rng.choice(
    CATEGORIES,
    size=n
)


# ============================================================
# PRODUCT DETAILS
# ============================================================

row_product_name = []
row_correct_hsn = []
row_correct_rate = []

for category in row_category:

    products = PRODUCTS_BY_CAT[
        category
    ]

    selected = products.iloc[
        rng.integers(
            0,
            len(products)
        )
    ]

    row_product_name.append(
        selected["Product_Name"]
    )

    row_correct_hsn.append(
        str(
            selected[
                "Correct_HSN_Code"
            ]
        ).zfill(6)
    )

    row_correct_rate.append(
        float(
            selected[
                "Applicable_GST_Rate"
            ]
        )
    )


row_product_id = rng.choice(
    product_ids_pool,
    size=n
)


# ============================================================
# DATES
# ============================================================

date_start = datetime(
    2024,
    4,
    1
)

date_end = datetime(
    2026,
    8,
    31
)

date_range_days = (
    date_end
    - date_start
).days

order_offsets = rng.integers(
    0,
    date_range_days + 1,
    size=n
)

order_dates = [
    date_start
    + timedelta(
        days=int(offset)
    )
    for offset in order_offsets
]

ship_offsets = rng.integers(
    0,
    15,
    size=n
)

ship_dates = [
    order_date
    + timedelta(
        days=int(offset)
    )
    for order_date, offset
    in zip(
        order_dates,
        ship_offsets
    )
]


# ============================================================
# PAYMENT
# ============================================================

payment_days = np.clip(
    rng.lognormal(
        mean=2.55,
        sigma=0.55,
        size=n
    ).astype(int)
    + 1,
    1,
    110
)

payment_dates = [
    ship_date
    + timedelta(
        days=int(days)
    )
    for ship_date, days
    in zip(
        ship_dates,
        payment_days
    )
]


def financial_year(date):

    if date.month >= 4:
        return date.year

    return date.year - 1


financial_years = [
    financial_year(date)
    for date in order_dates
]


# ============================================================
# QUANTITY / STOCK
# ============================================================

quantity = rng.integers(
    1,
    200,
    size=n
)

stock_noise_flag = (
    rng.random(n)
    < 0.12
)

warehouse_stock = np.empty(
    n,
    dtype=int
)

for i in range(n):

    q = quantity[i]

    if stock_noise_flag[i]:

        percentage = (
            rng.uniform(
                0.06,
                0.35
            )
            * rng.choice(
                [-1, 1]
            )
        )

        warehouse_stock[i] = max(
            0,
            int(
                round(
                    q
                    * (
                        1
                        + percentage
                    )
                )
            )
        )

    else:

        percentage = rng.uniform(
            -0.03,
            0.03
        )

        warehouse_stock[i] = max(
            0,
            int(
                round(
                    q
                    * (
                        1
                        + percentage
                    )
                )
            )
        )


# ============================================================
# PRICE / DISCOUNT
# ============================================================

unit_price = np.round(
    np.exp(
        rng.uniform(
            np.log(50),
            np.log(15000),
            size=n
        )
    ),
    2
)

discount = np.empty(n)

high_discount_flag = (
    rng.random(n)
    < 0.07
)

normal_discount_mask = (
    ~high_discount_flag
)

discount[
    normal_discount_mask
] = np.round(
    rng.uniform(
        0.0,
        0.30,
        size=normal_discount_mask.sum()
    ),
    2
)

discount[
    high_discount_flag
] = np.round(
    rng.uniform(
        0.31,
        0.45,
        size=high_discount_flag.sum()
    ),
    2
)


# ============================================================
# BASE AMOUNT
# ============================================================

base_amount = np.empty(n)

for i in range(n):

    if high_discount_flag[i]:

        implied_discount = rng.uniform(
            0.0,
            0.30
        )

        base_amount[i] = round(
            quantity[i]
            * unit_price[i]
            * (
                1
                - implied_discount
            ),
            2
        )

    else:

        base_amount[i] = round(
            quantity[i]
            * unit_price[i]
            * (
                1
                - discount[i]
            ),
            2
        )


# ============================================================
# GST
# ============================================================

gst_rate = np.array(
    row_correct_rate
)

gst_mismatch_flag = (
    rng.random(n)
    < 0.05
)

gst_amount = np.round(
    base_amount
    * gst_rate,
    2
)

for i in range(n):

    if gst_mismatch_flag[i]:

        factor = rng.uniform(
            0.70,
            1.40
        )

        gst_amount[i] = round(
            gst_amount[i]
            * factor,
            2
        )


total_invoice_value = np.round(
    base_amount
    + gst_amount,
    2
)


# ============================================================
# PAYMENT MODE
# ============================================================

payment_modes = rng.choice(
    [
        "Cash",
        "Credit Card",
        "UPI",
        "RTGS",
        "NEFT",
        "Net Banking",
        "Debit Card"
    ],
    size=n
)


# ============================================================
# CASH TOTAL
# ============================================================

vendor_day_cash_total = np.zeros(
    n
)

cash_mask = (
    payment_modes == "Cash"
)

for i in np.where(
    cash_mask
)[0]:

    if rng.random() < 0.15:

        vendor_day_cash_total[i] = round(
            total_invoice_value[i]
            * rng.uniform(
                1.0,
                2.2
            ),
            2
        )

    else:

        vendor_day_cash_total[i] = (
            total_invoice_value[i]
        )


# ============================================================
# MANUAL ENTRY
# ============================================================

is_manual_entry = (
    rng.random(n)
    < 0.15
).astype(int)

supervisor_signoff = np.zeros(
    n,
    dtype=int
)

manual_indices = np.where(
    is_manual_entry == 1
)[0]

signoff_flags = (
    rng.random(
        len(manual_indices)
    )
    < 0.80
)

supervisor_signoff[
    manual_indices[
        signoff_flags
    ]
] = 1


# ============================================================
# MSME AGREEMENT
# ============================================================

vendor_msme_lookup = (
    vendor_master[
        "Vendor_MSME_Status"
    ].to_dict()
)

row_msme_status = np.array(
    [
        vendor_msme_lookup[vendor]
        for vendor in row_vendor
    ]
)

written_agreement = np.zeros(
    n,
    dtype=int
)

msme_eligible = (
    row_msme_status
    != "Not Registered"
)

written_agreement[
    msme_eligible
] = (
    rng.random(
        msme_eligible.sum()
    )
    < 0.45
).astype(int)


# ============================================================
# WEEKEND
# ============================================================

weekend_transaction = np.array(
    [
        1
        if date.weekday() >= 5
        else 0
        for date in order_dates
    ]
)

weekend_justification = np.zeros(
    n,
    dtype=int
)

weekend_indices = np.where(
    weekend_transaction == 1
)[0]

justification_flags = (
    rng.random(
        len(weekend_indices)
    )
    < 0.74
)

weekend_justification[
    weekend_indices[
        justification_flags
    ]
] = 1


# ============================================================
# CFO APPROVAL
# ============================================================

cfo_approval = np.zeros(
    n,
    dtype=int
)

high_discount_indices = np.where(
    high_discount_flag
)[0]

cfo_flags = (
    rng.random(
        len(high_discount_indices)
    )
    < 0.28
)

cfo_approval[
    high_discount_indices[
        cfo_flags
    ]
] = 1


# ============================================================
# APPROVAL TIMESTAMPS
# ============================================================

submission_hour = rng.integers(
    0,
    24,
    size=n
)

submission_ts = [
    order_date.replace(
        hour=int(hour),
        minute=0,
        second=0
    )
    for order_date, hour
    in zip(
        order_dates,
        submission_hour
    )
]

approval_status = rng.choice(
    [
        "Conditionally Approved",
        "Pending",
        "Approved",
        "Rejected"
    ],
    size=n,
    p=[
        0.45,
        0.47,
        0.06,
        0.02
    ]
)

approval_turnaround = np.empty(
    n
)

decision_ts = []

for i in range(n):

    if approval_status[i] == "Pending":

        hours = rng.integers(
            20,
            40320
        )

        approval_turnaround[i] = (
            hours
        )

        decision_ts.append(
            datetime(
                2099,
                12,
                31
            )
        )

    else:

        hours = max(
            1,
            int(
                rng.exponential(
                    10
                )
            )
        )

        approval_turnaround[i] = (
            hours
        )

        decision_ts.append(
            submission_ts[i]
            + timedelta(
                hours=int(hours)
            )
        )


approved_by = rng.choice(
    [
        "Mgr_Gupta",
        "Mgr_Rao",
        "Mgr_Sharma",
        "Mgr_Patel",
        "Mgr_Iyer",
        "System_Auto"
    ],
    size=n,
    p=[
        0.20,
        0.20,
        0.19,
        0.19,
        0.18,
        0.04
    ]
)


# ============================================================
# E-WAY BILL
# ============================================================

ewb_number = []

for i in range(n):

    if total_invoice_value[i] <= 50000:

        ewb_number.append(
            "NOT_REQUIRED"
        )

    else:

        if rng.random() < 0.10:

            ewb_number.append(
                "MISSING"
            )

        else:

            ewb_number.append(
                "EWB"
                + "".join(
                    rng.choice(
                        list(
                            string.digits
                        ),
                        12
                    )
                )
            )


# ============================================================
# ITC / GST RETURN
# ============================================================

itc_claimed = (
    gst_amount.copy()
)

vendor_filing_lookup = (
    vendor_master[
        "Vendor_GST_Filing_Status"
    ].to_dict()
)

row_filing_status = np.array(
    [
        vendor_filing_lookup[vendor]
        for vendor in row_vendor
    ]
)

gstr2b_reflected = np.empty(
    n
)

for i in range(n):

    if (
        row_filing_status[i]
        == "Not Filed"
    ):

        gstr2b_reflected[i] = 0.0

    else:

        if rng.random() < 0.04:

            gstr2b_reflected[i] = round(
                itc_claimed[i]
                * rng.uniform(
                    0.0,
                    0.9
                ),
                2
            )

        else:

            gstr2b_reflected[i] = (
                itc_claimed[i]
            )

itc_mismatch = np.round(
    itc_claimed
    - gstr2b_reflected,
    2
)


# ============================================================
# IDENTIFIERS
# ============================================================

invoice_ids = [
    f"INV{2000001 + i}"
    for i in range(n)
]

transaction_ids = [
    f"TXN{2000001 + i}"
    for i in range(n)
]


# ============================================================
# HSN
# ============================================================

hsn_code = []
hsn_validation = []

for i in range(n):

    random_value = rng.random()

    correct_hsn = (
        row_correct_hsn[i]
    )

    if random_value < 0.05:

        hsn_code.append(
            "NOT PROVIDED"
        )

        hsn_validation.append(
            "Missing - HSN Mandatory on GST Portal (BR-016)"
        )

    elif random_value < 0.08:

        wrong_hsn = str(
            rng.integers(
                100000,
                999999
            )
        )

        hsn_code.append(
            wrong_hsn
        )

        hsn_validation.append(
            "Invalid - HSN/Rate Mismatch on GST Portal (BR-016)"
        )

    else:

        hsn_code.append(
            correct_hsn
        )

        hsn_validation.append(
            "Valid"
        )


# ============================================================
# SUPPLIER STATE / TAX TYPE
# ============================================================

supplier_state_code = np.array(
    [
        vendor_master.loc[
            vendor,
            "Supplier_State_Code"
        ]
        for vendor in row_vendor
    ]
)

supplier_state = [
    STATE_NAME[
        int(state_code)
    ]
    for state_code
    in supplier_state_code
]

place_of_supply = [
    (
        "Intrastate (Same State)"
        if int(state_code)
        == KARNATAKA_CODE
        else
        "Interstate (Different State)"
    )
    for state_code
    in supplier_state_code
]

expected_tax_type = [
    (
        "CGST+SGST"
        if place.startswith(
            "Intrastate"
        )
        else
        "IGST"
    )
    for place in place_of_supply
]


# ============================================================
# TAX ENTRIES
# ============================================================

cgst_entered = np.zeros(
    n
)

sgst_entered = np.zeros(
    n
)

igst_entered = np.zeros(
    n
)

tax_type_validation = []

tax_error_flag = (
    rng.random(n)
    < 0.07
)

for i in range(n):

    intrastate = (
        expected_tax_type[i]
        == "CGST+SGST"
    )

    correct_entry = (
        not tax_error_flag[i]
    )

    use_intrastate_entry = (
        intrastate
        if correct_entry
        else not intrastate
    )

    if use_intrastate_entry:

        cgst_entered[i] = round(
            gst_amount[i] / 2,
            2
        )

        sgst_entered[i] = round(
            gst_amount[i] / 2,
            2
        )

    else:

        igst_entered[i] = round(
            gst_amount[i],
            2
        )

    if correct_entry:

        tax_type_validation.append(
            "OK"
        )

    else:

        entered_type = (
            "CGST+SGST"
            if use_intrastate_entry
            else "IGST"
        )

        tax_type_validation.append(
            f"ERROR - Place of Supply is "
            f"{place_of_supply[i]}; "
            f"{expected_tax_type[i]} required but "
            f"{entered_type} was entered"
        )


# ============================================================
# 4. ASSEMBLE DATAFRAME
# ============================================================

print("\n[4/8] Building transaction dataframe...")

df = pd.DataFrame(
    {
        "Invoice_ID":
            invoice_ids,

        "Transaction_ID":
            transaction_ids,

        "Vendor_ID":
            row_vendor,

        "GSTIN":
            [
                vendor_master.loc[
                    vendor,
                    "GSTIN"
                ]
                for vendor in row_vendor
            ],

        "Vendor_MSME_Status":
            row_msme_status,

        "Vendor_GST_Filing_Status":
            row_filing_status,

        "Order_Date":
            order_dates,

        "Ship_Date":
            ship_dates,

        "Payment_Date":
            payment_dates,

        "Payment_Days_Taken":
            payment_days,

        "Financial_Year":
            financial_years,

        "Category":
            row_category,

        "Product_Name":
            row_product_name,

        "Product_ID":
            row_product_id,

        "Quantity":
            quantity,

        "Warehouse_Stock_Qty":
            warehouse_stock,

        "Unit_Price":
            unit_price,

        "Discount":
            discount,

        "Base_Amount":
            base_amount,

        "GST_Rate":
            gst_rate,

        "GST_Amount":
            gst_amount,

        "Total_Invoice_Value":
            total_invoice_value,

        "Payment_Mode":
            payment_modes,

        "Vendor_Day_Cash_Total":
            vendor_day_cash_total,

        "Is_Manual_Entry":
            is_manual_entry,

        "Supervisor_Signoff":
            supervisor_signoff,

        "Written_Agreement_MSME":
            written_agreement,

        "Weekend_Transaction":
            weekend_transaction,

        "Weekend_Justification_Provided":
            weekend_justification,

        "CFO_Approval_Obtained":
            cfo_approval,

        "Submission_Timestamp":
            submission_ts,

        "Decision_Timestamp":
            decision_ts,

        "Approval_Turnaround_Hours":
            approval_turnaround.astype(int),

        "Approval_Status":
            approval_status,

        "Approved_By":
            approved_by,

        "EWB_Number":
            ewb_number,

        "ITC_Claimed_Amount":
            itc_claimed,

        "GSTR2B_Reflected_Amount":
            gstr2b_reflected,

        "ITC_Mismatch_Amount":
            itc_mismatch,

        "HSN_Code":
            hsn_code,

        "HSN_Validation_Status":
            hsn_validation,

        "Supplier_State_Code":
            supplier_state_code,

        "Supplier_State":
            supplier_state,

        "Buyer_State":
            BUYER_STATE,

        "Place_of_Supply":
            place_of_supply,

        "Expected_Tax_Type":
            expected_tax_type,

        "CGST_Entered":
            cgst_entered,

        "SGST_Entered":
            sgst_entered,

        "IGST_Entered":
            igst_entered,

        "Tax_Type_Validation":
            tax_type_validation,
    }
)


# ============================================================
# 5. VENDOR FY CUMULATIVE PURCHASE
# ============================================================

print(
    "\n[5/8] Calculating cumulative purchase "
    "and TDS..."
)

df = (
    df
    .sort_values(
        [
            "Vendor_ID",
            "Financial_Year",
            "Order_Date",
            "Transaction_ID"
        ]
    )
    .reset_index(drop=True)
)

df[
    "Vendor_FY_Cumulative_Purchase"
] = (
    df
    .groupby(
        [
            "Vendor_ID",
            "Financial_Year"
        ]
    )[
        "Base_Amount"
    ]
    .cumsum()
    .round(2)
)


# ============================================================
# TDS
# ============================================================

TDS_THRESHOLD = 5_000_000

cumulative_before = (
    df[
        "Vendor_FY_Cumulative_Purchase"
    ]
    - df[
        "Base_Amount"
    ]
)

tds_applicable = (
    df[
        "Vendor_FY_Cumulative_Purchase"
    ]
    > TDS_THRESHOLD
).astype(int)

tds_required = np.zeros(
    len(df)
)

for i in range(len(df)):

    before = (
        cumulative_before.iloc[i]
    )

    after = (
        df[
            "Vendor_FY_Cumulative_Purchase"
        ].iloc[i]
    )

    base = (
        df[
            "Base_Amount"
        ].iloc[i]
    )

    if before >= TDS_THRESHOLD:

        tds_required[i] = round(
            0.001 * base,
            2
        )

    elif after > TDS_THRESHOLD:

        tds_required[i] = round(
            0.001
            * (
                after
                - TDS_THRESHOLD
            ),
            2
        )

    else:

        tds_required[i] = 0.0


df[
    "TDS_Applicable"
] = tds_applicable

df[
    "TDS_Required_Amount"
] = tds_required


tds_deducted = np.zeros(
    len(df),
    dtype=int
)

applicable_indices = np.where(
    tds_applicable.values == 1
)[0]

deduction_flags = (
    rng.random(
        len(applicable_indices)
    )
    < 0.88
)

tds_deducted[
    applicable_indices[
        deduction_flags
    ]
] = 1

df[
    "TDS_Deducted_Flag"
] = tds_deducted


# ============================================================
# 6. RESTORE TRANSACTION ORDER
# ============================================================

print(
    "\n[6/8] Restoring transaction order..."
)

df = (
    df
    .sort_values(
        "Invoice_ID"
    )
    .reset_index(drop=True)
)


# ============================================================
# EXACT 54-COLUMN SCHEMA
# ============================================================

COLUMN_ORDER = [

    "Invoice_ID",
    "Transaction_ID",
    "Vendor_ID",
    "GSTIN",
    "Vendor_MSME_Status",
    "Vendor_GST_Filing_Status",
    "Order_Date",
    "Ship_Date",
    "Payment_Date",
    "Payment_Days_Taken",
    "Financial_Year",
    "Category",
    "Product_Name",
    "Product_ID",
    "Quantity",
    "Warehouse_Stock_Qty",
    "Unit_Price",
    "Discount",
    "Base_Amount",
    "GST_Rate",
    "GST_Amount",
    "Total_Invoice_Value",
    "Payment_Mode",
    "Vendor_Day_Cash_Total",
    "Is_Manual_Entry",
    "Supervisor_Signoff",
    "Written_Agreement_MSME",
    "Weekend_Transaction",
    "Weekend_Justification_Provided",
    "CFO_Approval_Obtained",
    "Submission_Timestamp",
    "Decision_Timestamp",
    "Approval_Turnaround_Hours",
    "Approval_Status",
    "Approved_By",
    "EWB_Number",
    "ITC_Claimed_Amount",
    "GSTR2B_Reflected_Amount",
    "ITC_Mismatch_Amount",
    "Vendor_FY_Cumulative_Purchase",
    "TDS_Applicable",
    "TDS_Required_Amount",
    "TDS_Deducted_Flag",
    "HSN_Code",
    "HSN_Validation_Status",
    "Supplier_State_Code",
    "Supplier_State",
    "Buyer_State",
    "Place_of_Supply",
    "Expected_Tax_Type",
    "CGST_Entered",
    "SGST_Entered",
    "IGST_Entered",
    "Tax_Type_Validation",
]


# ============================================================
# SCHEMA VALIDATION
# ============================================================

print(
    "\n[7/8] Validating generated dataset..."
)

actual_columns = list(
    df.columns
)

missing_columns = [
    column
    for column in COLUMN_ORDER
    if column not in actual_columns
]

extra_columns = [
    column
    for column in actual_columns
    if column not in COLUMN_ORDER
]

if missing_columns:

    raise ValueError(
        f"Missing columns: {missing_columns}"
    )

if extra_columns:

    raise ValueError(
        f"Unexpected columns: {extra_columns}"
    )


df = df[
    COLUMN_ORDER
]


# ============================================================
# VALIDATION CHECKS
# ============================================================

if len(df) != N_ROWS:

    raise ValueError(
        f"Expected {N_ROWS} rows, "
        f"generated {len(df)}."
    )


if not df[
    "Invoice_ID"
].is_unique:

    raise ValueError(
        "Duplicate Invoice_ID values detected."
    )


if not df[
    "Transaction_ID"
].is_unique:

    raise ValueError(
        "Duplicate Transaction_ID values detected."
    )


if df[
    "Vendor_ID"
].isna().any():

    raise ValueError(
        "Missing Vendor_ID detected."
    )


if df[
    "Order_Date"
].isna().any():

    raise ValueError(
        "Missing Order_Date detected."
    )


if (
    df[
        "Base_Amount"
    ] < 0
).any():

    raise ValueError(
        "Negative Base_Amount detected."
    )


if (
    df[
        "Quantity"
    ] <= 0
).any():

    raise ValueError(
        "Invalid Quantity detected."
    )


# ============================================================
# SAVE XLSX
# ============================================================

print(
    "\n[8/8] Saving unseen dataset..."
)

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

df.to_excel(
    OUTPUT_FILE,
    index=False,
    engine="openpyxl"
)


# ============================================================
# FINAL SUMMARY
# ============================================================

print("\n" + "=" * 80)
print("UNSEEN DATASET GENERATED SUCCESSFULLY")
print("=" * 80)

print(
    f"\nOK Rows       : {len(df):,}"
)

print(
    f"OK Columns    : {len(df.columns)}"
)

print(
    f"OK Unique invoices     : "
    f"{df['Invoice_ID'].nunique():,}"
)

print(
    f"OK Unique transactions : "
    f"{df['Transaction_ID'].nunique():,}"
)

print(
    f"OK Unique vendors      : "
    f"{df['Vendor_ID'].nunique():,}"
)

print(
    f"OK Schema              : "
    f"{'VALID' if list(df.columns) == COLUMN_ORDER else 'INVALID'}"
)

print(
    f"OK Output file:"
)

print(
    f"  {OUTPUT_FILE}"
)

print("\nThis dataset is NEW synthetic data.")
print("It is NOT used to train the ML model.")
print("It is intended for frozen-model audit testing.")

print("\n" + "=" * 80)
print("NEXT STEP")
print("=" * 80)

print(
    "\nRun:"
)

print(
    'python engine\\audit_engine.py audit '
    '"data\\unseen_test_dataset.xlsx"'
)