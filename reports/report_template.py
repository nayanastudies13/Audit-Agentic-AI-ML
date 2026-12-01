# import os
# from pathlib import Path

# from docx import Document
# from docx.enum.section import WD_ORIENT
# from docx.enum.text import WD_ALIGN_PARAGRAPH
# from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
# from docx.shared import Inches, Pt
# from docx.oxml import OxmlElement
# from docx.oxml.ns import qn


# # ================================================================
# # BASIC HELPERS
# # ================================================================

# def safe_int(value, default=0):
#     try:
#         if value is None:
#             return default
#         return int(value)
#     except Exception:
#         return default


# def safe_float(value, default=0.0):
#     try:
#         if value is None:
#             return default
#         return float(value)
#     except Exception:
#         return default


# def format_number(value):
#     try:
#         return f"{int(value):,}"
#     except Exception:
#         return str(value)


# def format_percentage(value):
#     try:
#         return f"{float(value):.2f}%"
#     except Exception:
#         return "N/A"


# def get_value(record, keys, default=""):
#     """
#     Return the first meaningful value from a dictionary.

#     Empty strings, None and NaN are treated as missing.
#     """

#     if not isinstance(record, dict):
#         return default

#     for key in keys:

#         if key not in record:
#             continue

#         value = record[key]

#         if value is None:
#             continue

#         try:
#             if value != value:
#                 continue
#         except Exception:
#             pass

#         if isinstance(value, str):
#             if not value.strip():
#                 continue

#         return value

#     return default


# # ================================================================
# # DOCUMENT FORMATTING
# # ================================================================

# def set_cell_shading(cell, fill):
#     """
#     Set background shading for a table cell.
#     """

#     tc_pr = cell._tc.get_or_add_tcPr()

#     shd = tc_pr.find(qn("w:shd"))

#     if shd is None:
#         shd = OxmlElement("w:shd")
#         tc_pr.append(shd)

#     shd.set(
#         qn("w:fill"),
#         fill,
#     )


# def set_cell_text(
#     cell,
#     text,
#     bold=False,
#     size=9,
# ):
#     """
#     Safely populate a table cell.
#     """

#     cell.text = ""

#     paragraph = cell.paragraphs[0]

#     paragraph.alignment = (
#         WD_ALIGN_PARAGRAPH.LEFT
#     )

#     run = paragraph.add_run(
#         "" if text is None else str(text)
#     )

#     run.bold = bold
#     run.font.size = Pt(size)

#     cell.vertical_alignment = (
#         WD_CELL_VERTICAL_ALIGNMENT.CENTER
#     )


# def style_table(
#     table,
#     widths=None,
# ):
#     """
#     Apply consistent professional formatting to tables.
#     """

#     table.style = "Table Grid"

#     if widths:

#         for row in table.rows:

#             for index, width in enumerate(widths):

#                 if index < len(row.cells):

#                     row.cells[index].width = (
#                         Inches(width)
#                     )

#     if table.rows:

#         for cell in table.rows[0].cells:

#             set_cell_shading(
#                 cell,
#                 "D9EAF7",
#             )

#             for paragraph in cell.paragraphs:

#                 for run in paragraph.runs:

#                     run.bold = True
#                     run.font.size = Pt(9)


# def add_heading(
#     document,
#     text,
#     level=1,
# ):
#     """
#     Add formatted report heading.
#     """

#     paragraph = document.add_paragraph()

#     run = paragraph.add_run(
#         str(text)
#     )

#     run.bold = True

#     if level == 1:

#         run.font.size = Pt(15)

#         paragraph.paragraph_format.space_before = (
#             Pt(12)
#         )

#         paragraph.paragraph_format.space_after = (
#             Pt(6)
#         )

#     elif level == 2:

#         run.font.size = Pt(12)

#         paragraph.paragraph_format.space_before = (
#             Pt(9)
#         )

#         paragraph.paragraph_format.space_after = (
#             Pt(4)
#         )

#     else:

#         run.font.size = Pt(10)

#     return paragraph


# def add_body(
#     document,
#     text,
#     bold=False,
# ):
#     """
#     Add normal report paragraph.
#     """

#     paragraph = document.add_paragraph()

#     paragraph.alignment = (
#         WD_ALIGN_PARAGRAPH.JUSTIFY
#     )

#     run = paragraph.add_run(
#         "" if text is None else str(text)
#     )

#     run.font.size = Pt(10)
#     run.bold = bold

#     paragraph.paragraph_format.space_after = (
#         Pt(5)
#     )

#     return paragraph


# def add_bullet(
#     document,
#     text,
# ):
#     """
#     Add bullet-point paragraph.
#     """

#     paragraph = document.add_paragraph(
#         style="List Bullet"
#     )

#     run = paragraph.add_run(
#         "" if text is None else str(text)
#     )

#     run.font.size = Pt(10)

#     return paragraph


# def add_page_number(paragraph):
#     """
#     Add dynamic Word PAGE field.
#     """

#     run = paragraph.add_run()

#     fld_char1 = OxmlElement(
#         "w:fldChar"
#     )

#     fld_char1.set(
#         qn("w:fldCharType"),
#         "begin",
#     )

#     instr_text = OxmlElement(
#         "w:instrText"
#     )

#     instr_text.set(
#         qn("xml:space"),
#         "preserve",
#     )

#     instr_text.text = "PAGE"

#     fld_char2 = OxmlElement(
#         "w:fldChar"
#     )

#     fld_char2.set(
#         qn("w:fldCharType"),
#         "end",
#     )

#     run._r.append(
#         fld_char1
#     )

#     run._r.append(
#         instr_text
#     )

#     run._r.append(
#         fld_char2
#     )


# def configure_section(
#     section,
#     landscape=False,
# ):
#     """
#     Configure page orientation and margins.
#     """

#     if landscape:

#         section.orientation = (
#             WD_ORIENT.LANDSCAPE
#         )

#         section.page_width = Inches(11)
#         section.page_height = Inches(8.5)

#     else:

#         section.orientation = (
#             WD_ORIENT.PORTRAIT
#         )

#         section.page_width = Inches(8.5)
#         section.page_height = Inches(11)

#     section.top_margin = Inches(0.65)
#     section.bottom_margin = Inches(0.65)
#     section.left_margin = Inches(0.7)
#     section.right_margin = Inches(0.7)


# def configure_footer(section):
#     """
#     Configure confidential footer and page number.
#     """

#     footer = section.footer

#     paragraph = footer.paragraphs[0]

#     paragraph.alignment = (
#         WD_ALIGN_PARAGRAPH.CENTER
#     )

#     paragraph.text = (
#         "CONFIDENTIAL — INTERNAL AUDIT USE | Page "
#     )

#     for run in paragraph.runs:

#         run.font.size = Pt(8)

#     add_page_number(
#         paragraph
#     )


# def set_document_defaults(document):
#     """
#     Set document-wide defaults.
#     """

#     styles = document.styles

#     normal = styles["Normal"]

#     normal.font.name = "Arial"
#     normal.font.size = Pt(10)

#     for section in document.sections:

#         configure_section(
#             section
#         )

#         configure_footer(
#             section
#         )


# # ================================================================
# # NARRATIVE NORMALIZATION
# # ================================================================

# def normalize_narrative_text(text):
#     """
#     Clean minor narrative inconsistencies.
#     """

#     if text is None:
#         return ""

#     text = str(text)

#     replacements = {

#         "final final held-out":
#             "held-out",

#         "final final":
#             "final",

#     }

#     for old, new in replacements.items():

#         text = text.replace(
#             old,
#             new,
#         )

#     return text


# # ================================================================
# # GENERIC TABLE
# # ================================================================

# def add_two_column_table(
#     document,
#     rows,
# ):
#     """
#     Create a simple two-column Item / Value table.
#     """

#     table = document.add_table(
#         rows=1,
#         cols=2,
#     )

#     set_cell_text(
#         table.rows[0].cells[0],
#         "Item",
#         bold=True,
#     )

#     set_cell_text(
#         table.rows[0].cells[1],
#         "Value",
#         bold=True,
#     )

#     for key, value in rows:

#         cells = table.add_row().cells

#         set_cell_text(
#             cells[0],
#             key,
#         )

#         set_cell_text(
#             cells[1],
#             value,
#         )

#     style_table(
#         table,
#         widths=[
#             2.8,
#             4.8,
#         ],
#     )

#     return table


# # ================================================================
# # FINDING / ACTION NORMALIZATION
# # ================================================================

# def normalize_findings(findings):
#     """
#     Normalize findings into list of dictionaries.
#     """

#     if findings is None:
#         return []

#     if hasattr(findings, "to_dict"):

#         try:

#             findings = findings.to_dict(
#                 orient="records"
#             )

#         except Exception:
#             pass

#     if isinstance(findings, dict):
#         findings = [findings]

#     if not isinstance(
#         findings,
#         (list, tuple),
#     ):
#         return []

#     return [
#         dict(item)
#         for item in findings
#         if isinstance(item, dict)
#     ]


# def normalize_actions(actions):
#     """
#     Normalize management actions into list of dictionaries.
#     """

#     if actions is None:
#         return []

#     if hasattr(actions, "to_dict"):

#         try:

#             actions = actions.to_dict(
#                 orient="records"
#             )

#         except Exception:
#             pass

#     if isinstance(actions, dict):
#         actions = [actions]

#     if not isinstance(
#         actions,
#         (list, tuple),
#     ):
#         return []

#     return [
#         dict(item)
#         for item in actions
#         if isinstance(item, dict)
#     ]


# # ================================================================
# # FINDING-SPECIFIC DESCRIPTION
# # ================================================================

# def get_finding_description(
#     finding,
#     rule="",
# ):
#     """
#     Return a meaningful human-readable description for the
#     finding.

#     The source finding may contain a generic description such as
#     "Automated control exception identified."

#     In that case, use a rule-specific description so that the
#     report overview is informative.
#     """

#     # ------------------------------------------------------------
#     # First try a genuinely specific source description.
#     # ------------------------------------------------------------

#     description = get_value(
#         finding,
#         [
#             "Finding_Description",
#             "Finding Description",
#             "Risk_Description",
#             "Risk Description",
#             "Condition",
#         ],
#         None,
#     )

#     generic_descriptions = {
#         "",
#         "automated control exception identified",
#         "automated control exception identified.",
#         "automated analytical exception identified",
#         "automated analytical exception identified.",
#         "management attention",
#         "management attention required",
#     }

#     if description is not None:

#         normalized = (
#             str(description)
#             .strip()
#             .lower()
#         )

#         if normalized not in generic_descriptions:

#             return str(
#                 description
#             )

#     # ------------------------------------------------------------
#     # Rule-specific descriptions.
#     # ------------------------------------------------------------

#     rule_key = str(
#         rule
#     ).strip().upper()

#     descriptions = {

#         "BR001": (
#             "Invoice value exceeds ₹50,000 and the "
#             "required E-Way Bill is missing."
#         ),

#         "BR002": (
#             "Manual transaction was recorded without "
#             "the required supervisor signoff."
#         ),

#         "BR003": (
#             "Potential duplicate transaction identified "
#             "within the defined duplicate-detection window."
#         ),

#         "BR004": (
#             "Transaction quantity differs from warehouse "
#             "stock quantity by more than the defined 5% "
#             "variance threshold."
#         ),

#         "BR005": (
#             "Weekend transaction was identified without "
#             "the required business justification."
#         ),

#         "BR006": (
#             "Entered GST amount does not match the "
#             "expected GST calculation."
#         ),

#         "BR007": (
#             "Vendor, GSTIN, state-code or GST filing-status "
#             "verification condition failed."
#         ),

#         "BR008": (
#             "ML Risk Score is at or above the defined "
#             "HIGH-risk threshold of 80."
#         ),

#         "BR010": (
#             "Discount exceeds the defined threshold and "
#             "the required CFO approval was not obtained."
#         ),

#         "BR013": (
#             "TDS is applicable and required, but the "
#             "required deduction was not recorded."
#         ),

#         "BR014": (
#             "Payment for an eligible Micro/Small MSME vendor "
#             "exceeds the applicable payment-time condition."
#         ),

#         "BR015": (
#             "ITC claimed does not match the amount reflected "
#             "in GSTR-2B."
#         ),

#         "BR016": (
#             "HSN validation status is not recorded as valid."
#         ),

#         "BR017": (
#             "Tax-type validation condition failed for "
#             "the transaction."
#         ),
#     }

#     if rule_key in descriptions:

#         return descriptions[
#             rule_key
#         ]

#     # ------------------------------------------------------------
#     # Final fallback.
#     # ------------------------------------------------------------

#     significance = get_value(
#         finding,
#         [
#             "Significance",
#             "Audit_Significance",
#         ],
#         None,
#     )

#     if significance is not None:

#         normalized = (
#             str(significance)
#             .strip()
#             .lower()
#         )

#         if normalized not in generic_descriptions:

#             return str(
#                 significance
#             )

#     return (
#         "Automated control exception identified."
#     )


# # ================================================================
# # CONTRIBUTION %
# # ================================================================

# def calculate_contribution(
#     affected_transactions,
#     total_rule_violations,
# ):
#     """
#     Contribution % =
#         affected transactions /
#         total individual rule-failure instances
#         × 100

#     This is intentionally not a unique-transaction percentage.
#     A transaction may violate more than one rule.
#     """

#     affected = safe_float(
#         affected_transactions,
#         0,
#     )

#     total = safe_float(
#         total_rule_violations,
#         0,
#     )

#     if total <= 0:
#         return None

#     return round(
#         (
#             affected / total
#         ) * 100,
#         2,
#     )


# # ================================================================
# # CREATE REPORT
# # ================================================================

# def create_report(
#     output_path,
#     metadata,
#     risk_data,
#     findings,
#     management_actions,
#     narrative,
#     validation,
# ):
#     """
#     Generate the final Internal Audit Analytics Report.

#     IMPORTANT:
#     All current audit values come from the current metadata,
#     risk analysis and findings. No old reference-test audit
#     results are hardcoded into the report.
#     """

#     metadata = metadata or {}
#     risk_data = risk_data or {}
#     narrative = narrative or {}
#     validation = validation or {}

#     findings = normalize_findings(
#         findings
#     )

#     management_actions = normalize_actions(
#         management_actions
#     )

#     # ============================================================
#     # CURRENT AUDIT POPULATION
#     # ============================================================

#     current_population = safe_int(
#         metadata.get(
#             "report_population",
#             0,
#         )
#     )

#     ca_fail = safe_int(
#         metadata.get(
#             "ca_fail",
#             0,
#         )
#     )

#     ca_pass = safe_int(
#         metadata.get(
#             "ca_pass",
#             0,
#         )
#     )

#     integrated_high = safe_int(
#         metadata.get(
#             "integrated_high",
#             0,
#         )
#     )

#     integrated_low = safe_int(
#         metadata.get(
#             "integrated_low",
#             0,
#         )
#     )

#     ml_high = safe_int(
#         metadata.get(
#             "ml_high",
#             0,
#         )
#     )

#     ml_normal = safe_int(
#         metadata.get(
#             "ml_normal",
#             0,
#         )
#     )

#     average_score = metadata.get(
#         "average_ml_risk_score"
#     )

#     rule_violations = safe_int(
#         metadata.get(
#             "rule_violations",
#             0,
#         )
#     )

#     active_findings = safe_int(
#         metadata.get(
#             "active_findings",
#             len(findings),
#         )
#     )

#     management_action_count = safe_int(
#         metadata.get(
#             "management_actions",
#             len(management_actions),
#         )
#     )

#     source_file = metadata.get(
#         "source_file",
#         "Uploaded dataset",
#     )

#     # ============================================================
#     # REFERENCE MODEL INFORMATION
#     # ============================================================

#     reference_training = metadata.get(
#         "reference_training_population"
#     )

#     reference_development = metadata.get(
#         "reference_development_population"
#     )

#     reference_test = metadata.get(
#         "reference_test_population"
#     )

#     model_name = metadata.get(
#         "model_name",
#         "Isolation Forest",
#     )

#     risk_score_scale = metadata.get(
#         "risk_score_scale",
#         "0-100 percentile-based analytical score",
#     )

#     ml_threshold = safe_int(
#         metadata.get(
#             "ml_high_threshold",
#             80,
#         )
#     )

#     # ============================================================
#     # DOCUMENT
#     # ============================================================

#     document = Document()

#     set_document_defaults(
#         document
#     )

#     # ============================================================
#     # COVER PAGE
#     # ============================================================

#     title = document.add_paragraph()

#     title.alignment = (
#         WD_ALIGN_PARAGRAPH.CENTER
#     )

#     run = title.add_run(
#         "INTERNAL AUDIT ANALYTICS REPORT"
#     )

#     run.bold = True
#     run.font.size = Pt(22)

#     subtitle = document.add_paragraph()

#     subtitle.alignment = (
#         WD_ALIGN_PARAGRAPH.CENTER
#     )

#     run = subtitle.add_run(
#         "Retail Transaction Risk & Compliance"
#     )

#     run.bold = True
#     run.font.size = Pt(15)

#     subtitle2 = document.add_paragraph()

#     subtitle2.alignment = (
#         WD_ALIGN_PARAGRAPH.CENTER
#     )

#     run = subtitle2.add_run(
#         "AI-Enabled Continuous Auditing and "
#         "Machine Learning Risk Assessment"
#     )

#     run.font.size = Pt(11)

#     document.add_paragraph()

#     cover_rows = [

#         (
#             "Report Type",
#             (
#                 "Internal Audit Analytics / "
#                 "Continuous Auditing Support"
#             ),
#         ),

#         (
#             "Audit Area",
#             "Retail Transaction Risk & Compliance",
#         ),

#         (
#             "Current Audit Population",
#             (
#                 f"{current_population:,} "
#                 f"transactions"
#             ),
#         ),

#         (
#             "Source Dataset",
#             str(source_file),
#         ),

#         (
#             "Reference ML Model",
#             str(model_name),
#         ),

#         (
#             "Report Status",
#             "Current Uploaded Dataset Audit",
#         ),

#         (
#             "Quality Control Status",
#             str(
#                 metadata.get(
#                     "qc_status",
#                     "PASSED",
#                 )
#             ),
#         ),
#     ]

#     add_two_column_table(
#         document,
#         cover_rows,
#     )

#     document.add_page_break()

#     # ============================================================
#     # 1. EXECUTIVE SUMMARY
#     # ============================================================

#     add_heading(
#         document,
#         "1. Executive Summary",
#         1,
#     )

#     ca_fail_pct = (
#         (
#             ca_fail
#             / current_population
#         )
#         * 100
#         if current_population
#         else 0
#     )

#     ca_pass_pct = (
#         (
#             ca_pass
#             / current_population
#         )
#         * 100
#         if current_population
#         else 0
#     )

#     executive_text = (
#         f"This internal audit analytics report presents "
#         f"the automated results for the current uploaded "
#         f"audit population of {current_population:,} "
#         f"transactions sourced from {source_file}. "
#         f"The continuous auditing analysis identified "
#         f"{ca_fail:,} CA FAIL transactions "
#         f"({format_percentage(ca_fail_pct)}) "
#         f"and {ca_pass:,} CA PASS transactions "
#         f"({format_percentage(ca_pass_pct)}). "
#         f"Machine learning risk scoring categorized "
#         f"{ml_high:,} transactions as ML HIGH and "
#         f"{ml_normal:,} as ML NORMAL."
#     )

#     add_body(
#         document,
#         executive_text,
#     )

#     integrated_text = (
#         f"The integrated risk assessment classified "
#         f"{integrated_high:,} transactions as Integrated "
#         f"HIGH and {integrated_low:,} as Integrated LOW. "
#         f"The analysis recorded {rule_violations:,} "
#         f"individual rule-failure instances across "
#         f"{active_findings} active findings. "
#         f"{management_action_count} corresponding "
#         f"management action recommendations were prepared. "
#         f"The generated-report validation status was "
#         f"{validation.get('status', 'NOT AVAILABLE')}."
#     )

#     add_body(
#         document,
#         integrated_text,
#     )

#     # ============================================================
#     # KEY METRICS
#     # ============================================================

#     add_heading(
#         document,
#         "Key Audit Metrics",
#         2,
#     )

#     table = document.add_table(
#         rows=1,
#         cols=2,
#     )

#     set_cell_text(
#         table.rows[0].cells[0],
#         "Audit Metric",
#         bold=True,
#     )

#     set_cell_text(
#         table.rows[0].cells[1],
#         "Value",
#         bold=True,
#     )

#     metrics = [

#         (
#             "Current Audit Population",
#             format_number(
#                 current_population
#             ),
#         ),

#         (
#             "CA FAIL Transactions",
#             format_number(
#                 ca_fail
#             ),
#         ),

#         (
#             "CA PASS Transactions",
#             format_number(
#                 ca_pass
#             ),
#         ),

#         (
#             "Integrated HIGH-Risk Classification",
#             format_number(
#                 integrated_high
#             ),
#         ),

#         (
#             "Integrated LOW-Risk Classification",
#             format_number(
#                 integrated_low
#             ),
#         ),

#         (
#             "ML HIGH-Risk Classification",
#             format_number(
#                 ml_high
#             ),
#         ),

#         (
#             "ML Normal-Risk Classification",
#             format_number(
#                 ml_normal
#             ),
#         ),

#         (
#             "Individual CA Rule-Failure Instances",
#             format_number(
#                 rule_violations
#             ),
#         ),

#         (
#             "Average ML Risk Score",
#             (
#                 f"{safe_float(average_score):.2f}"
#                 if average_score is not None
#                 else "N/A"
#             ),
#         ),

#         (
#             "Active Audit Findings",
#             format_number(
#                 active_findings
#             ),
#         ),

#         (
#             "Management Action Recommendations",
#             format_number(
#                 management_action_count
#             ),
#         ),
#     ]

#     for key, value in metrics:

#         cells = table.add_row().cells

#         set_cell_text(
#             cells[0],
#             key,
#         )

#         set_cell_text(
#             cells[1],
#             value,
#         )

#     style_table(
#         table,
#         widths=[
#             4.8,
#             2.5,
#         ],
#     )

#     # ============================================================
#     # 2. AUDIT SCOPE & BASIS
#     # ============================================================

#     add_heading(
#         document,
#         "2. Audit Scope & Basis",
#         1,
#     )

#     add_body(
#         document,
#         (
#             f"The audit scope is restricted to the current "
#             f"uploaded audit population of {current_population:,} "
#             f"transactions contained in {source_file}. "
#             "The frozen reference machine-learning model "
#             "was applied without retraining on the uploaded "
#             "dataset."
#         ),
#     )

#     add_body(
#         document,
#         (
#             "The current uploaded audit population is "
#             "reported separately from the populations used "
#             "to develop and evaluate the frozen reference "
#             "model. A newly uploaded dataset is not treated "
#             "as the original reference-model held-out test "
#             "population."
#         ),
#     )

#     add_heading(
#         document,
#         "Reference Model Population",
#         2,
#     )

#     reference_rows = [

#         (
#             "Reference Training Population",
#             (
#                 format_number(
#                     reference_training
#                 )
#                 if reference_training is not None
#                 else "Not available"
#             ),
#         ),

#         (
#             "Reference Development Population",
#             (
#                 format_number(
#                     reference_development
#                 )
#                 if reference_development is not None
#                 else "Not available"
#             ),
#         ),

#         (
#             "Reference Test Population",
#             (
#                 format_number(
#                     reference_test
#                 )
#                 if reference_test is not None
#                 else "Not available"
#             ),
#         ),
#     ]

#     add_two_column_table(
#         document,
#         reference_rows,
#     )

#     # ============================================================
#     # 3. AUDIT APPROACH & PROCEDURES
#     # ============================================================

#     add_heading(
#         document,
#         "3. Audit Approach & Procedures Performed",
#         1,
#     )

#     procedures = [

#         (
#             "Prepared and validated the transaction data "
#             "supplied in the current uploaded dataset."
#         ),

#         (
#             "Validated the uploaded dataset against the "
#             "required retail transaction schema and "
#             "feature definitions."
#         ),

#         (
#             "Applied the frozen reference machine-learning "
#             "model without retraining it on the uploaded "
#             "dataset."
#         ),

#         (
#             "Applied deterministic continuous-auditing rules "
#             "to the current audit population."
#         ),

#         (
#             "Converted machine-learning anomaly severity "
#             "into the validated 0–100 percentile-based "
#             "Risk_Score."
#         ),

#         (
#             f"Applied the validated ML risk threshold of "
#             f"Risk_Score >= {ml_threshold} for ML HIGH "
#             "classification."
#         ),

#         (
#             "Integrated ML risk indicators with continuous-"
#             "auditing rule exceptions to produce the final "
#             "integrated risk status."
#         ),

#         (
#             "Consolidated rule-level exceptions into the "
#             "audit finding register and generated recommended "
#             "corrective actions."
#         ),

#         (
#             "Performed deterministic reconciliation of "
#             "population counts, risk classifications, "
#             "findings, management actions and report metrics."
#         ),

#         (
#             "Generated the audit narrative through the "
#             "Agentic AI reporting layer and validated the "
#             "report against the source audit results."
#         ),
#     ]

#     for procedure in procedures:

#         add_bullet(
#             document,
#             procedure,
#         )

#     add_heading(
#         document,
#         "Audit Period",
#         2,
#     )

#     add_body(
#         document,
#         (
#             "Not specified in the supplied transaction "
#             "dataset. The report therefore does not assign "
#             "an accounting or financial year that is not "
#             "supported by source data."
#         ),
#     )

#     # ============================================================
#     # 4. OVERALL RISK ASSESSMENT
#     # ============================================================

#     add_heading(
#         document,
#         "4. Overall Risk Assessment",
#         1,
#     )

#     add_two_column_table(
#         document,
#         [

#             (
#                 "Overall Assessment",
#                 (
#                     "Automated exceptions identified; "
#                     "management review required"
#                 ),
#             ),

#             (
#                 "Current Audit Population",
#                 format_number(
#                     current_population
#                 ),
#             ),

#             (
#                 "Integrated HIGH",
#                 format_number(
#                     integrated_high
#                 ),
#             ),

#             (
#                 "Integrated LOW",
#                 format_number(
#                     integrated_low
#                 ),
#             ),

#             (
#                 "CA FAIL",
#                 format_number(
#                     ca_fail
#                 ),
#             ),

#             (
#                 "CA PASS",
#                 format_number(
#                     ca_pass
#                 ),
#             ),

#             (
#                 "ML HIGH",
#                 format_number(
#                     ml_high
#                 ),
#             ),

#             (
#                 "ML Normal",
#                 format_number(
#                     ml_normal
#                 ),
#             ),

#             (
#                 "Average ML Risk Score",
#                 (
#                     f"{safe_float(average_score):.2f}"
#                     if average_score is not None
#                     else "N/A"
#                 ),
#             ),
#         ],
#     )

#     add_heading(
#         document,
#         "Automated Risk Identification vs. Human Audit Judgment",
#         2,
#     )

#     add_body(
#         document,
#         (
#             "Automated Risk Identification: deterministic "
#             "continuous-auditing rules and machine-learning "
#             "analytics identify potential control exceptions "
#             "and statistical anomalies."
#         ),
#     )

#     add_body(
#         document,
#         (
#             "Human Audit Judgment: final determination requires "
#             "human review, contextual verification, supporting "
#             "evidence and management assessment."
#         ),
#     )

#     # ============================================================
#     # RISK DISTRIBUTION
#     # ============================================================

#     add_heading(
#         document,
#         "Risk Distribution",
#         2,
#     )

#     risk_table = document.add_table(
#         rows=1,
#         cols=3,
#     )

#     for index, header in enumerate(
#         [
#             "Final Risk Classification",
#             "Transaction Count",
#             "Percentage",
#         ]
#     ):

#         set_cell_text(
#             risk_table.rows[0].cells[index],
#             header,
#             bold=True,
#         )

#     for label, count in [

#         (
#             "HIGH",
#             integrated_high,
#         ),

#         (
#             "LOW",
#             integrated_low,
#         ),
#     ]:

#         cells = risk_table.add_row().cells

#         percentage = (
#             (
#                 count
#                 / current_population
#             )
#             * 100
#             if current_population
#             else 0
#         )

#         set_cell_text(
#             cells[0],
#             label,
#         )

#         set_cell_text(
#             cells[1],
#             format_number(
#                 count
#             ),
#         )

#         set_cell_text(
#             cells[2],
#             format_percentage(
#                 percentage
#             ),
#         )

#     total_cells = (
#         risk_table.add_row().cells
#     )

#     set_cell_text(
#         total_cells[0],
#         "TOTAL",
#         bold=True,
#     )

#     set_cell_text(
#         total_cells[1],
#         format_number(
#             integrated_high
#             + integrated_low
#         ),
#         bold=True,
#     )

#     set_cell_text(
#         total_cells[2],
#         "100.00%",
#         bold=True,
#     )

#     style_table(
#         risk_table,
#         widths=[
#             3.2,
#             2.0,
#             1.5,
#         ],
#     )

#     # ============================================================
#     # 5. KEY AUDIT FINDINGS
#     # ============================================================

#     add_heading(
#         document,
#         "5. Key Audit Findings",
#         1,
#     )

#     add_body(
#         document,
#         (
#             f"The continuous audit procedures identified "
#             f"{active_findings} active findings across the "
#             f"{current_population:,}-transaction current "
#             "audit population. These findings represent "
#             "automated control exceptions requiring human "
#             "verification."
#         ),
#     )

#     # ============================================================
#     # 5.1 FINDINGS OVERVIEW
#     # ============================================================

#     add_heading(
#         document,
#         "5.1 Findings Overview",
#         2,
#     )

#     findings_table = document.add_table(
#         rows=1,
#         cols=5,
#     )

#     headers = [

#         "Finding",

#         "Rule",

#         "Affected",

#         "Affected %",

#         "Finding Description",
#     ]

#     for index, header in enumerate(
#         headers
#     ):

#         set_cell_text(
#             findings_table.rows[0].cells[index],
#             header,
#             bold=True,
#             size=8,
#         )

#     for index, finding in enumerate(
#         findings,
#         start=1,
#     ):

#         finding_id = get_value(
#             finding,
#             [
#                 "Finding_ID",
#                 "Finding ID",
#                 "finding_id",
#                 "FindingID",
#             ],
#             f"F-{index:03d}",
#         )

#         rule = get_value(
#             finding,
#             [
#                 "Rule",
#                 "Rule_ID",
#                 "Rule ID",
#                 "rule",
#             ],
#             "",
#         )

#         affected = safe_int(
#             get_value(
#                 finding,
#                 [
#                     "Affected_Transactions",
#                     "Affected Transactions",
#                     "Affected_Txns",
#                     "Affected Txns",
#                 ],
#                 0,
#             )
#         )

#         affected_percentage = get_value(
#             finding,
#             [
#                 "Affected_Percentage",
#                 "Affected Percentage",
#                 "Affected %",
#             ],
#             None,
#         )

#         if affected_percentage is None:

#             affected_percentage = (
#                 (
#                     affected
#                     / current_population
#                 )
#                 * 100
#                 if current_population
#                 else 0
#             )

#         # ========================================================
#         # FIX:
#         # Use meaningful rule-specific description.
#         # ========================================================

#         description = get_finding_description(
#             finding,
#             rule,
#         )

#         cells = (
#             findings_table.add_row().cells
#         )

#         set_cell_text(
#             cells[0],
#             finding_id,
#             size=8,
#         )

#         set_cell_text(
#             cells[1],
#             rule,
#             size=8,
#         )

#         set_cell_text(
#             cells[2],
#             format_number(
#                 affected
#             ),
#             size=8,
#         )

#         set_cell_text(
#             cells[3],
#             format_percentage(
#                 affected_percentage
#             ),
#             size=8,
#         )

#         set_cell_text(
#             cells[4],
#             description,
#             size=8,
#         )

#     style_table(
#         findings_table,
#         widths=[
#             0.75,
#             0.65,
#             0.8,
#             0.85,
#             4.05,
#         ],
#     )

#     # ============================================================
#     # 5.2 DETAILED FINDINGS
#     # ============================================================

#     add_heading(
#         document,
#         "5.2 Detailed Findings",
#         2,
#     )

#     for index, finding in enumerate(
#         findings,
#         start=1,
#     ):

#         finding_id = get_value(
#             finding,
#             [
#                 "Finding_ID",
#                 "Finding ID",
#                 "finding_id",
#             ],
#             f"F-{index:03d}",
#         )

#         rule = get_value(
#             finding,
#             [
#                 "Rule",
#                 "Rule_ID",
#                 "Rule ID",
#             ],
#             "",
#         )

#         # Use the same meaningful description here.
#         description = get_finding_description(
#             finding,
#             rule,
#         )

#         affected = safe_int(
#             get_value(
#                 finding,
#                 [
#                     "Affected_Transactions",
#                     "Affected Transactions",
#                     "Affected_Txns",
#                     "Affected Txns",
#                 ],
#                 0,
#             )
#         )

#         affected_percentage = get_value(
#             finding,
#             [
#                 "Affected_Percentage",
#                 "Affected Percentage",
#                 "Affected %",
#             ],
#             None,
#         )

#         if affected_percentage is None:

#             affected_percentage = (
#                 (
#                     affected
#                     / current_population
#                 )
#                 * 100
#                 if current_population
#                 else 0
#             )

#         significance = get_value(
#             finding,
#             [
#                 "Significance",
#                 "Audit_Significance",
#             ],
#             "Automated analytical exception",
#         )

#         criteria = get_value(
#             finding,
#             [
#                 "Criteria",
#                 "Rule_Criteria",
#                 "Control_Criteria",
#             ],
#             (
#                 f"Exception condition defined by "
#                 f"automated rule {rule}."
#             ),
#         )

#         risk_impact = get_value(
#             finding,
#             [
#                 "Risk_Potential_Impact",
#                 "Risk / Potential Impact",
#                 "Potential_Impact",
#                 "Risk_Impact",
#             ],
#             (
#                 "The exception may indicate a control "
#                 "weakness or documentation/compliance issue. "
#                 "Actual business impact must be established "
#                 "through human audit review."
#             ),
#         )

#         root_cause = get_value(
#             finding,
#             [
#                 "Root_Cause_Assessment",
#                 "Root Cause Assessment",
#                 "Root_Cause",
#             ],
#             (
#                 "Not determined through automated analytics. "
#                 "Root cause requires management investigation "
#                 "and auditor validation."
#             ),
#         )

#         add_heading(
#             document,
#             (
#                 f"{finding_id} — {rule} — "
#                 f"{description}"
#             ),
#             3,
#         )

#         add_body(
#             document,
#             "Automated Risk Classification",
#             bold=True,
#         )

#         add_body(
#             document,
#             (
#                 f"Affected Population: "
#                 f"{affected:,} transactions "
#                 f"({format_percentage(affected_percentage)} "
#                 f"of the current audit population)"
#             ),
#         )

#         add_body(
#             document,
#             f"Audit Significance: {significance}",
#         )

#         add_body(
#             document,
#             f"Criteria: {criteria}",
#         )

#         add_body(
#             document,
#             (
#                 f"Risk / Potential Impact: "
#                 f"{risk_impact}"
#             ),
#         )

#         add_body(
#             document,
#             (
#                 f"Root Cause Assessment: "
#                 f"{root_cause}"
#             ),
#         )

#     add_body(
#         document,
#         (
#             "Note: The automated test results establish the "
#             "condition identified by the defined rule. Root "
#             "cause, actual business impact and final audit "
#             "disposition require supporting evidence and "
#             "human review."
#         ),
#     )

#     # ============================================================
#     # 5.3 DETAILED FINDING REGISTER
#     # ============================================================

#     add_heading(
#         document,
#         "5.3 Detailed Finding Register",
#         2,
#     )

#     register = document.add_table(
#         rows=1,
#         cols=7,
#     )

#     register_headers = [

#         "Finding ID",

#         "Rule",

#         "Finding Description",

#         "Affected Txns",

#         "Affected %",

#         "Contribution %",

#         "Significance",
#     ]

#     for index, header in enumerate(
#         register_headers
#     ):

#         set_cell_text(
#             register.rows[0].cells[index],
#             header,
#             bold=True,
#             size=8,
#         )

#     for index, finding in enumerate(
#         findings,
#         start=1,
#     ):

#         finding_id = get_value(
#             finding,
#             [
#                 "Finding_ID",
#                 "Finding ID",
#                 "finding_id",
#             ],
#             f"F-{index:03d}",
#         )

#         rule = get_value(
#             finding,
#             [
#                 "Rule",
#                 "Rule_ID",
#                 "Rule ID",
#             ],
#             "",
#         )

#         # ========================================================
#         # FIX:
#         # Use rule-specific description instead of generic text.
#         # ========================================================

#         description = get_finding_description(
#             finding,
#             rule,
#         )

#         affected = safe_int(
#             get_value(
#                 finding,
#                 [
#                     "Affected_Transactions",
#                     "Affected Transactions",
#                     "Affected_Txns",
#                     "Affected Txns",
#                 ],
#                 0,
#             )
#         )

#         affected_percentage = get_value(
#             finding,
#             [
#                 "Affected_Percentage",
#                 "Affected Percentage",
#                 "Affected %",
#             ],
#             None,
#         )

#         if affected_percentage is None:

#             affected_percentage = (
#                 (
#                     affected
#                     / current_population
#                 )
#                 * 100
#                 if current_population
#                 else 0
#             )

#         contribution = calculate_contribution(
#             affected,
#             rule_violations,
#         )

#         significance = get_value(
#             finding,
#             [
#                 "Significance",
#                 "Audit_Significance",
#             ],
#             "Automated analytical exception",
#         )

#         cells = (
#             register.add_row().cells
#         )

#         values = [

#             finding_id,

#             rule,

#             description,

#             format_number(
#                 affected
#             ),

#             format_percentage(
#                 affected_percentage
#             ),

#             (
#                 format_percentage(
#                     contribution
#                 )
#                 if contribution is not None
#                 else "N/A"
#             ),

#             significance,
#         ]

#         for cell, value in zip(
#             cells,
#             values,
#         ):

#             set_cell_text(
#                 cell,
#                 value,
#                 size=7,
#             )

#     style_table(
#         register,
#         widths=[
#             0.7,
#             0.55,
#             2.7,
#             0.8,
#             0.75,
#             0.85,
#             1.05,
#         ],
#     )

#     add_body(
#         document,
#         (
#             "Contribution % is calculated as affected "
#             "transactions divided by total individual "
#             "rule-failure instances. Because a single "
#             "transaction may violate multiple rules, "
#             "contribution percentages are not expected "
#             "to sum to 100%."
#         ),
#     )

#     # ============================================================
#     # 6. RISK ANALYSIS
#     # ============================================================

#     add_heading(
#         document,
#         "6. Risk Analysis",
#         1,
#     )

#     risk_text = (
#         f"Risk_Score is a percentile-based metric ranging "
#         f"from 0 to 100, where ML HIGH is defined as a score "
#         f"of {ml_threshold} or greater. It is an analytical "
#         "indicator and does not represent a probability, "
#         "confidence measure, monetary value or estimate of "
#         "financial loss."
#     )

#     add_body(
#         document,
#         risk_text,
#     )

#     if average_score is not None:

#         add_body(
#             document,
#             (
#                 f"The current population exhibited an average "
#                 f"ML Risk Score of "
#                 f"{safe_float(average_score):.2f}."
#             ),
#         )

#     add_body(
#         document,
#         (
#             f"The analytical engine logged "
#             f"{rule_violations:,} rule-failure instances. "
#             "This figure measures total rule-level exception "
#             "events rather than unique transactions, because "
#             "an individual transaction may violate multiple "
#             "rules."
#         ),
#     )

#     add_body(
#         document,
#         (
#             f"The {active_findings} active automated findings "
#             "represent risk indicators and automated "
#             "analytical control exceptions. Root cause was "
#             "not determined through automated analytics and "
#             "requires management investigation and auditor "
#             "validation."
#         ),
#     )

#     # ============================================================
#     # 7. MANAGEMENT ACTION PLAN
#     # ============================================================

#     add_heading(
#         document,
#         "7. Recommended Corrective Action Plan",
#         1,
#     )

#     add_body(
#         document,
#         (
#             "The following actions are recommendations for "
#             "management consideration. They represent proposed "
#             "remediation steps and should not be interpreted "
#             "as completed remediation or as management responses."
#         ),
#     )

#     action_table = document.add_table(
#         rows=1,
#         cols=7,
#     )

#     action_headers = [

#         "Finding ID",

#         "Rule",

#         "Affected Txns",

#         "Affected %",

#         "Priority",

#         "Responsible Function",

#         "Recommended Corrective Action",
#     ]

#     for index, header in enumerate(
#         action_headers
#     ):

#         set_cell_text(
#             action_table.rows[0].cells[index],
#             header,
#             bold=True,
#             size=8,
#         )

#     # ============================================================
#     # FINDING LOOKUP
#     # ============================================================

#     finding_lookup = {}

#     for finding in findings:

#         finding_id = get_value(
#             finding,
#             [
#                 "Finding_ID",
#                 "Finding ID",
#                 "finding_id",
#             ],
#             "",
#         )

#         if finding_id:

#             finding_lookup[
#                 str(finding_id)
#             ] = finding

#     # ============================================================
#     # FALLBACK MANAGEMENT ACTIONS
#     # ============================================================

#     if not management_actions:

#         for index, finding in enumerate(
#             findings,
#             start=1,
#         ):

#             finding_id = get_value(
#                 finding,
#                 [
#                     "Finding_ID",
#                     "Finding ID",
#                     "finding_id",
#                 ],
#                 f"F-{index:03d}",
#             )

#             rule = get_value(
#                 finding,
#                 [
#                     "Rule",
#                     "Rule_ID",
#                     "Rule ID",
#                 ],
#                 "",
#             )

#             management_actions.append(
#                 {
#                     "Finding_ID": finding_id,

#                     "Rule": rule,

#                     "Affected_Transactions": (
#                         get_value(
#                             finding,
#                             [
#                                 "Affected_Transactions",
#                                 "Affected Transactions",
#                                 "Affected_Txns",
#                                 "Affected Txns",
#                             ],
#                             0,
#                         )
#                     ),

#                     "Affected_Percentage": (
#                         get_value(
#                             finding,
#                             [
#                                 "Affected_Percentage",
#                                 "Affected Percentage",
#                                 "Affected %",
#                             ],
#                             None,
#                         )
#                     ),

#                     "Priority": (
#                         get_value(
#                             finding,
#                             [
#                                 "Priority",
#                                 "Risk_Priority",
#                                 "Risk Priority",
#                             ],
#                             "Management attention",
#                         )
#                     ),

#                     "Responsible_Function": (
#                         "Relevant Process Owner"
#                     ),

#                     "Recommended_Corrective_Action": (
#                         "Investigate the identified "
#                         "exception, validate supporting "
#                         "evidence and implement corrective "
#                         "controls where required."
#                     ),
#                 }
#             )

#     # ============================================================
#     # MANAGEMENT ACTION TABLE
#     # ============================================================

#     for action in management_actions:

#         finding_id = get_value(
#             action,
#             [
#                 "Finding_ID",
#                 "Finding ID",
#                 "finding_id",
#             ],
#             "",
#         )

#         source_finding = (
#             finding_lookup.get(
#                 str(finding_id),
#                 {},
#             )
#         )

#         rule = get_value(
#             action,
#             [
#                 "Rule",
#                 "Rule_ID",
#                 "Rule ID",
#             ],
#             get_value(
#                 source_finding,
#                 [
#                     "Rule",
#                     "Rule_ID",
#                     "Rule ID",
#                 ],
#                 "",
#             ),
#         )

#         affected = get_value(
#             action,
#             [
#                 "Affected_Transactions",
#                 "Affected Transactions",
#                 "Affected_Txns",
#                 "Affected Txns",
#             ],
#             get_value(
#                 source_finding,
#                 [
#                     "Affected_Transactions",
#                     "Affected Transactions",
#                     "Affected_Txns",
#                     "Affected Txns",
#                 ],
#                 0,
#             ),
#         )

#         affected = safe_int(
#             affected,
#             0,
#         )

#         affected_percentage = get_value(
#             action,
#             [
#                 "Affected_Percentage",
#                 "Affected Percentage",
#                 "Affected %",
#             ],
#             get_value(
#                 source_finding,
#                 [
#                     "Affected_Percentage",
#                     "Affected Percentage",
#                     "Affected %",
#                 ],
#                 None,
#             ),
#         )

#         if affected_percentage is None:

#             affected_percentage = (
#                 (
#                     affected
#                     / current_population
#                 )
#                 * 100
#                 if current_population
#                 else 0
#             )

#         priority = get_value(
#             action,
#             [
#                 "Priority",
#                 "Risk_Priority",
#                 "Risk Priority",
#             ],
#             get_value(
#                 source_finding,
#                 [
#                     "Priority",
#                     "Risk_Priority",
#                     "Risk Priority",
#                 ],
#                 "Management attention",
#             ),
#         )

#         responsible_function = get_value(
#             action,
#             [
#                 "Responsible_Function",
#                 "Responsible Function",
#                 "responsible_function",
#                 "Owner",
#                 "owner",
#             ],
#             None,
#         )

#         if not responsible_function:

#             responsible_function = (
#                 "Relevant Process Owner"
#             )

#         corrective_action = get_value(
#             action,
#             [
#                 "Recommended_Corrective_Action",
#                 "Recommended Corrective Action",
#                 "Corrective_Action",
#                 "Corrective Action",
#                 "Management_Action",
#                 "Management Action",
#             ],
#             None,
#         )

#         if not corrective_action:

#             corrective_action = (
#                 "Investigate the identified exception, "
#                 "validate supporting evidence and implement "
#                 "corrective controls where required."
#             )

#         cells = (
#             action_table.add_row().cells
#         )

#         values = [

#             finding_id,

#             rule,

#             format_number(
#                 affected
#             ),

#             format_percentage(
#                 affected_percentage
#             ),

#             priority,

#             responsible_function,

#             corrective_action,
#         ]

#         for cell, value in zip(
#             cells,
#             values,
#         ):

#             set_cell_text(
#                 cell,
#                 value,
#                 size=7,
#             )

#     style_table(
#         action_table,
#         widths=[
#             0.7,
#             0.55,
#             0.75,
#             0.7,
#             0.9,
#             1.25,
#             3.0,
#         ],
#     )

#     # ============================================================
#     # 7.1 MANAGEMENT ACCOUNTABILITY
#     # ============================================================

#     add_heading(
#         document,
#         "7.1 Management Accountability Note",
#         2,
#     )

#     add_body(
#         document,
#         (
#             "Responsible functions shown in the action plan "
#             "identify the business area best positioned to "
#             "investigate or remediate the corresponding "
#             "exception. Target dates, management responses "
#             "and closure status are not supplied by the "
#             "automated audit dataset and therefore are not "
#             "fabricated in this report."
#         ),
#     )

#     # ============================================================
#     # 8. OVERALL ASSESSMENT & CONCLUSION
#     # ============================================================

#     add_heading(
#         document,
#         "8. Overall Assessment & Conclusion",
#         1,
#     )

#     conclusion_text = (
#         f"The automated analytics performed on the "
#         f"{current_population:,} transactions in the current "
#         f"audit population identified "
#         f"{integrated_high:,} Integrated HIGH classifications "
#         f"and {rule_violations:,} individual rule-failure "
#         f"instances across {active_findings} active findings. "
#         "These results represent automated analytical "
#         "exceptions requiring human review and evidence-based "
#         "assessment."
#     )

#     add_body(
#         document,
#         conclusion_text,
#     )

#     add_body(
#         document,
#         (
#             "Audit Disposition: Automated findings require "
#             "management investigation and human audit "
#             "verification before any final determination "
#             "is made."
#         ),
#     )

#     # ============================================================
#     # 9. IMPORTANT LIMITATIONS
#     # ============================================================

#     add_heading(
#         document,
#         "9. Important Limitations",
#         1,
#     )

#     limitation_text = (
#         f"The analysis covers the {current_population:,} "
#         "transactions supplied in the current uploaded "
#         "dataset. The frozen reference ML model was applied "
#         "without retraining on the uploaded data. "
#         f"The Risk_Score is a 0–100 percentile-based "
#         f"analytical score, with Risk_Score >= {ml_threshold} "
#         "defining ML HIGH; it is not a probability, confidence "
#         "measure, monetary amount or estimate of impact. "
#         "Root cause and business impact were not determined "
#         "by the automated analytics."
#     )

#     add_body(
#         document,
#         limitation_text,
#     )

#     reference_limitation_parts = []

#     if reference_training is not None:

#         reference_limitation_parts.append(
#             f"The reference model training population "
#             f"contained {int(reference_training):,} transactions."
#         )

#     if reference_development is not None:

#         reference_limitation_parts.append(
#             f"The reference development population contained "
#             f"{int(reference_development):,} transactions."
#         )

#     if reference_test is not None:

#         reference_limitation_parts.append(
#             f"The original reference test population contained "
#             f"{int(reference_test):,} transactions."
#         )

#     if reference_limitation_parts:

#         add_body(
#             document,
#             " ".join(
#                 reference_limitation_parts
#             ),
#         )

#     add_body(
#         document,
#         (
#             "The percentile-based Risk_Score is calculated "
#             "within the current analyzed population and "
#             "should therefore not be interpreted as an "
#             "absolute probability or as directly comparable "
#             "across datasets."
#         ),
#     )

#     add_body(
#         document,
#         (
#             "No audit period was supplied in the source "
#             "metadata. Recommended actions remain subject "
#             "to management evaluation and human audit review."
#         ),
#     )

#     # ============================================================
#     # 10. AI / AGENTIC AUDIT METHODOLOGY
#     # ============================================================

#     add_heading(
#         document,
#         "10. AI / Agentic Audit Methodology",
#         1,
#     )

#     agent_table = document.add_table(
#         rows=1,
#         cols=2,
#     )

#     set_cell_text(
#         agent_table.rows[0].cells[0],
#         "Agent",
#         bold=True,
#     )

#     set_cell_text(
#         agent_table.rows[0].cells[1],
#         "Responsibility",
#         bold=True,
#     )

#     agent_rows = [

#         (
#             "Planner Agent",
#             (
#                 "Plans the sequence of audit analysis and "
#                 "report-generation tasks."
#             ),
#         ),

#         (
#             "Data Agent",
#             (
#                 "Processes the current uploaded dataset "
#                 "through the validated audit engine and "
#                 "supplies the resulting audit data to "
#                 "downstream agents."
#             ),
#         ),

#         (
#             "Risk Agent",
#             (
#                 "Analyzes the validated integrated-risk "
#                 "and ML-risk results."
#             ),
#         ),

#         (
#             "Findings Agent",
#             (
#                 "Analyzes active audit findings and prepares "
#                 "associated management action recommendations."
#             ),
#         ),

#         (
#             "Report Writer Agent",
#             (
#                 "Uses the LLM when available to generate "
#                 "professional audit narrative while "
#                 "preserving validated numerical results."
#             ),
#         ),

#         (
#             "Validation Agent",
#             (
#                 "Checks generated report data against "
#                 "validated source results before finalization."
#             ),
#         ),
#     ]

#     for agent, responsibility in agent_rows:

#         cells = (
#             agent_table.add_row().cells
#         )

#         set_cell_text(
#             cells[0],
#             agent,
#         )

#         set_cell_text(
#             cells[1],
#             responsibility,
#         )

#     style_table(
#         agent_table,
#         widths=[
#             1.8,
#             5.3,
#         ],
#     )

#     add_heading(
#         document,
#         "Report Validation Status",
#         2,
#     )

#     add_two_column_table(
#         document,
#         [

#             (
#                 "Validation Status",
#                 validation.get(
#                     "status",
#                     "NOT AVAILABLE",
#                 ),
#             ),

#             (
#                 "Validation Errors",
#                 format_number(
#                     len(
#                         validation.get(
#                             "errors",
#                             [],
#                         )
#                         or []
#                     )
#                 ),
#             ),

#             (
#                 "Validation Warnings",
#                 format_number(
#                     len(
#                         validation.get(
#                             "warnings",
#                             [],
#                         )
#                         or []
#                     )
#                 ),
#             ),
#         ],
#     )

#     # ============================================================
#     # 11. REPORT BASIS & APPENDIX
#     # ============================================================

#     add_heading(
#         document,
#         "11. Report Basis & Appendix",
#         1,
#     )

#     add_body(
#         document,
#         (
#             "Source of Truth: Numerical results in this report "
#             "are derived from validated audit outputs produced "
#             "by the existing machine-learning and continuous-"
#             "auditing engine."
#         ),
#     )

#     add_two_column_table(
#         document,
#         [

#             (
#                 "Current Audit Population",
#                 (
#                     f"{current_population:,} "
#                     "transactions"
#                 ),
#             ),

#             (
#                 "Source Dataset",
#                 str(source_file),
#             ),

#             (
#                 "Reference Model",
#                 str(model_name),
#             ),

#             (
#                 "Reference Training Population",
#                 (
#                     format_number(
#                         reference_training
#                     )
#                     if reference_training is not None
#                     else "Not available"
#                 ),
#             ),

#             (
#                 "Reference Development Population",
#                 (
#                     format_number(
#                         reference_development
#                     )
#                     if reference_development is not None
#                     else "Not available"
#                 ),
#             ),

#             (
#                 "Reference Test Population",
#                 (
#                     format_number(
#                         reference_test
#                     )
#                     if reference_test is not None
#                     else "Not available"
#                 ),
#             ),

#             (
#                 "Risk Score Scale",
#                 str(
#                     risk_score_scale
#                 ),
#             ),

#             (
#                 "ML HIGH Threshold",
#                 f"Risk_Score >= {ml_threshold}",
#             ),

#             (
#                 "Quality Control",
#                 str(
#                     metadata.get(
#                         "qc_status",
#                         "PASSED",
#                     )
#                 ),
#             ),

#             (
#                 "Generated Report Validation",
#                 str(
#                     validation.get(
#                         "status",
#                         "NOT AVAILABLE",
#                     )
#                 ),
#             ),
#         ],
#     )

#     # ============================================================
#     # 11.1 RULE CATALOGUE
#     # ============================================================

#     add_heading(
#         document,
#         "11.1 Rule Catalogue & Automated Test Criteria",
#         2,
#     )

#     rule_rows = [

#         (
#             "BR-001",
#             "High-value transaction with missing E-Way Bill",
#             "> ₹50,000 and EWB missing",
#         ),

#         (
#             "BR-002",
#             "Manual transaction without supervisor signoff",
#             "Manual entry and supervisor signoff absent",
#         ),

#         (
#             "BR-003",
#             "Potential duplicate transaction",
#             "Potential duplicate within defined 24-hour condition",
#         ),

#         (
#             "BR-004",
#             "Warehouse quantity mismatch",
#             "Absolute quantity variance exceeds 5% of warehouse stock",
#         ),

#         (
#             "BR-005",
#             "Weekend transaction without justification",
#             "Weekend transaction and justification not provided",
#         ),

#         (
#             "BR-006",
#             "GST calculation discrepancy",
#             "GST amount differs from Base Amount × GST Rate beyond ₹0.01 tolerance",
#         ),

#         (
#             "BR-007",
#             "Vendor / GSTIN verification",
#             "Vendor/GSTIN/state-code/filing validation condition not fully satisfied",
#         ),

#         (
#             "BR-008",
#             "ML risk-score threshold",
#             f"Risk_Score >= {ml_threshold}",
#         ),

#         (
#             "BR-010",
#             "Discount approval control",
#             "Discount > 30% and CFO approval not obtained",
#         ),

#         (
#             "BR-013",
#             "TDS compliance",
#             "TDS applicable and required but not deducted",
#         ),

#         (
#             "BR-014",
#             "MSME payment timeliness",
#             "Eligible Micro/Small MSME payment exceeds applicable 15/45-day condition",
#         ),

#         (
#             "BR-015",
#             "ITC / GSTR-2B mismatch",
#             "ITC mismatch amount > 0",
#         ),

#         (
#             "BR-016",
#             "HSN validation",
#             "HSN validation status is not valid",
#         ),

#         (
#             "BR-017",
#             "Tax type validation",
#             "Tax-type validation condition fails",
#         ),
#     ]

#     rule_table = document.add_table(
#         rows=1,
#         cols=3,
#     )

#     for index, header in enumerate(
#         [
#             "Rule",
#             "Control Test",
#             "Automated Failure Condition",
#         ]
#     ):

#         set_cell_text(
#             rule_table.rows[0].cells[index],
#             header,
#             bold=True,
#             size=8,
#         )

#     for rule, control, condition in rule_rows:

#         cells = (
#             rule_table.add_row().cells
#         )

#         set_cell_text(
#             cells[0],
#             rule,
#             size=8,
#         )

#         set_cell_text(
#             cells[1],
#             control,
#             size=8,
#         )

#         set_cell_text(
#             cells[2],
#             condition,
#             size=8,
#         )

#     style_table(
#         rule_table,
#         widths=[
#             0.7,
#             2.5,
#             3.9,
#         ],
#     )

#     add_body(
#         document,
#         (
#             "Rule criteria above reproduce the automated "
#             "conditions documented in the source project. "
#             "They are presented as analytics test criteria, "
#             "not as independent legal opinions. BR-009, "
#             "BR-011 and BR-012 were inactive and were not "
#             "included in the active finding population."
#         ),
#     )

#     # ============================================================
#     # 11.2 VALIDATION RESULTS
#     # ============================================================

#     add_heading(
#         document,
#         "11.2 Validation Results",
#         2,
#     )

#     validation_table = document.add_table(
#         rows=1,
#         cols=2,
#     )

#     set_cell_text(
#         validation_table.rows[0].cells[0],
#         "Validation Item",
#         bold=True,
#     )

#     set_cell_text(
#         validation_table.rows[0].cells[1],
#         "Result",
#         bold=True,
#     )

#     validation_rows = [

#         (
#             "Generated report validation status",
#             validation.get(
#                 "status",
#                 "NOT AVAILABLE",
#             ),
#         ),

#         (
#             "Validation errors",
#             len(
#                 validation.get(
#                     "errors",
#                     [],
#                 )
#                 or []
#             ),
#         ),

#         (
#             "Validation warnings",
#             len(
#                 validation.get(
#                     "warnings",
#                     [],
#                 )
#                 or []
#             ),
#         ),

#         (
#             "Current audit population",
#             format_number(
#                 current_population
#             ),
#         ),

#         (
#             "Current finding count",
#             format_number(
#                 active_findings
#             ),
#         ),
#     ]

#     for key, value in validation_rows:

#         cells = (
#             validation_table.add_row().cells
#         )

#         set_cell_text(
#             cells[0],
#             key,
#         )

#         set_cell_text(
#             cells[1],
#             value,
#         )

#     style_table(
#         validation_table,
#         widths=[
#             4.5,
#             2.5,
#         ],
#     )

#     # ============================================================
#     # 11.3 HUMAN REVIEW
#     # ============================================================

#     add_heading(
#         document,
#         "11.3 Human Review & Approval",
#         2,
#     )

#     add_body(
#         document,
#         (
#             "This report is an automated audit-analytics "
#             "deliverable. Before use as a formal internal-"
#             "audit communication, an authorized auditor "
#             "should review the underlying evidence, validate "
#             "the applicability of each rule, assess root "
#             "cause and impact, obtain management responses, "
#             "agree target dates where applicable, and approve "
#             "the final report."
#         ),
#     )

#     # ============================================================
#     # FINAL SAVE
#     # ============================================================

#     output_path = Path(
#         output_path
#     )

#     output_path.parent.mkdir(
#         parents=True,
#         exist_ok=True,
#     )

#     document.save(
#         str(output_path)
#     )

#     return str(
#         output_path
#     )

# import os
# from pathlib import Path

# from docx import Document
# from docx.enum.section import WD_ORIENT
# from docx.enum.text import WD_ALIGN_PARAGRAPH
# from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
# from docx.shared import Inches, Pt
# from docx.oxml import OxmlElement
# from docx.oxml.ns import qn


# # ================================================================
# # BASIC HELPERS
# # ================================================================

# def safe_int(value, default=0):
#     try:
#         if value is None:
#             return default
#         return int(value)
#     except Exception:
#         return default


# def safe_float(value, default=0.0):
#     try:
#         if value is None:
#             return default
#         return float(value)
#     except Exception:
#         return default


# def format_number(value):
#     try:
#         return f"{int(value):,}"
#     except Exception:
#         return str(value)


# def format_percentage(value):
#     try:
#         return f"{float(value):.2f}%"
#     except Exception:
#         return "N/A"


# def get_value(record, keys, default=""):
#     """
#     Return the first meaningful value from a dictionary.

#     Empty strings, None and NaN are treated as missing.
#     """

#     if not isinstance(record, dict):
#         return default

#     for key in keys:

#         if key not in record:
#             continue

#         value = record[key]

#         if value is None:
#             continue

#         try:
#             if value != value:
#                 continue
#         except Exception:
#             pass

#         if isinstance(value, str):
#             if not value.strip():
#                 continue

#         return value

#     return default


# # ================================================================
# # DOCUMENT FORMATTING
# # ================================================================

# def set_cell_shading(cell, fill):
#     """
#     Set background shading for a table cell.
#     """

#     tc_pr = cell._tc.get_or_add_tcPr()

#     shd = tc_pr.find(qn("w:shd"))

#     if shd is None:
#         shd = OxmlElement("w:shd")
#         tc_pr.append(shd)

#     shd.set(
#         qn("w:fill"),
#         fill,
#     )


# def set_cell_text(
#     cell,
#     text,
#     bold=False,
#     size=9,
# ):
#     """
#     Safely populate a table cell.
#     """

#     cell.text = ""

#     paragraph = cell.paragraphs[0]

#     paragraph.alignment = (
#         WD_ALIGN_PARAGRAPH.LEFT
#     )

#     run = paragraph.add_run(
#         "" if text is None else str(text)
#     )

#     run.bold = bold
#     run.font.size = Pt(size)

#     cell.vertical_alignment = (
#         WD_CELL_VERTICAL_ALIGNMENT.CENTER
#     )


# def style_table(
#     table,
#     widths=None,
# ):
#     """
#     Apply consistent professional formatting to tables.
#     """

#     table.style = "Table Grid"

#     if widths:

#         for row in table.rows:

#             for index, width in enumerate(widths):

#                 if index < len(row.cells):

#                     row.cells[index].width = (
#                         Inches(width)
#                     )

#     if table.rows:

#         for cell in table.rows[0].cells:

#             set_cell_shading(
#                 cell,
#                 "D9EAF7",
#             )

#             for paragraph in cell.paragraphs:

#                 for run in paragraph.runs:

#                     run.bold = True
#                     run.font.size = Pt(9)


# def add_heading(
#     document,
#     text,
#     level=1,
# ):
#     """
#     Add formatted report heading.
#     """

#     paragraph = document.add_paragraph()

#     run = paragraph.add_run(
#         str(text)
#     )

#     run.bold = True

#     if level == 1:

#         run.font.size = Pt(15)

#         paragraph.paragraph_format.space_before = (
#             Pt(12)
#         )

#         paragraph.paragraph_format.space_after = (
#             Pt(6)
#         )

#     elif level == 2:

#         run.font.size = Pt(12)

#         paragraph.paragraph_format.space_before = (
#             Pt(9)
#         )

#         paragraph.paragraph_format.space_after = (
#             Pt(4)
#         )

#     else:

#         run.font.size = Pt(10)

#     return paragraph


# def add_body(
#     document,
#     text,
#     bold=False,
# ):
#     """
#     Add normal report paragraph.
#     """

#     paragraph = document.add_paragraph()

#     paragraph.alignment = (
#         WD_ALIGN_PARAGRAPH.JUSTIFY
#     )

#     run = paragraph.add_run(
#         "" if text is None else str(text)
#     )

#     run.font.size = Pt(10)
#     run.bold = bold

#     paragraph.paragraph_format.space_after = (
#         Pt(5)
#     )

#     return paragraph


# def add_bullet(
#     document,
#     text,
# ):
#     """
#     Add bullet-point paragraph.
#     """

#     paragraph = document.add_paragraph(
#         style="List Bullet"
#     )

#     run = paragraph.add_run(
#         "" if text is None else str(text)
#     )

#     run.font.size = Pt(10)

#     return paragraph


# def add_page_number(paragraph):
#     """
#     Add dynamic Word PAGE field.
#     """

#     run = paragraph.add_run()

#     fld_char1 = OxmlElement(
#         "w:fldChar"
#     )

#     fld_char1.set(
#         qn("w:fldCharType"),
#         "begin",
#     )

#     instr_text = OxmlElement(
#         "w:instrText"
#     )

#     instr_text.set(
#         qn("xml:space"),
#         "preserve",
#     )

#     instr_text.text = "PAGE"

#     fld_char2 = OxmlElement(
#         "w:fldChar"
#     )

#     fld_char2.set(
#         qn("w:fldCharType"),
#         "end",
#     )

#     run._r.append(
#         fld_char1
#     )

#     run._r.append(
#         instr_text
#     )

#     run._r.append(
#         fld_char2
#     )


# def configure_section(
#     section,
#     landscape=False,
# ):
#     """
#     Configure page orientation and margins.
#     """

#     if landscape:

#         section.orientation = (
#             WD_ORIENT.LANDSCAPE
#         )

#         section.page_width = Inches(11)
#         section.page_height = Inches(8.5)

#     else:

#         section.orientation = (
#             WD_ORIENT.PORTRAIT
#         )

#         section.page_width = Inches(8.5)
#         section.page_height = Inches(11)

#     section.top_margin = Inches(0.65)
#     section.bottom_margin = Inches(0.65)
#     section.left_margin = Inches(0.7)
#     section.right_margin = Inches(0.7)


# def configure_footer(section):
#     """
#     Configure confidential footer and page number.
#     """

#     footer = section.footer

#     paragraph = footer.paragraphs[0]

#     paragraph.alignment = (
#         WD_ALIGN_PARAGRAPH.CENTER
#     )

#     paragraph.text = (
#         "CONFIDENTIAL — INTERNAL AUDIT USE | Page "
#     )

#     for run in paragraph.runs:

#         run.font.size = Pt(8)

#     add_page_number(
#         paragraph
#     )


# def set_document_defaults(document):
#     """
#     Set document-wide defaults.
#     """

#     styles = document.styles

#     normal = styles["Normal"]

#     normal.font.name = "Arial"
#     normal.font.size = Pt(10)

#     for section in document.sections:

#         configure_section(
#             section
#         )

#         configure_footer(
#             section
#         )


# # ================================================================
# # NARRATIVE NORMALIZATION
# # ================================================================

# def normalize_narrative_text(text):
#     """
#     Clean minor narrative inconsistencies.
#     """

#     if text is None:
#         return ""

#     text = str(text)

#     replacements = {

#         "final final held-out":
#             "held-out",

#         "final final":
#             "final",

#         "exceeds 50,000 ₹":
#             "exceeds ₹50,000",

#         "Bill > 50,000 ₹":
#             "Bill > ₹50,000",

#     }

#     for old, new in replacements.items():

#         text = text.replace(
#             old,
#             new,
#         )

#     return text


# # ================================================================
# # GENERIC TABLE
# # ================================================================

# def add_two_column_table(
#     document,
#     rows,
# ):
#     """
#     Create a simple two-column Item / Value table.
#     """

#     table = document.add_table(
#         rows=1,
#         cols=2,
#     )

#     set_cell_text(
#         table.rows[0].cells[0],
#         "Item",
#         bold=True,
#     )

#     set_cell_text(
#         table.rows[0].cells[1],
#         "Value",
#         bold=True,
#     )

#     for key, value in rows:

#         cells = table.add_row().cells

#         set_cell_text(
#             cells[0],
#             key,
#         )

#         set_cell_text(
#             cells[1],
#             value,
#         )

#     style_table(
#         table,
#         widths=[
#             2.8,
#             4.8,
#         ],
#     )

#     return table


# # ================================================================
# # FINDING / ACTION NORMALIZATION
# # ================================================================

# def normalize_findings(findings):
#     """
#     Normalize findings into list of dictionaries.
#     """

#     if findings is None:
#         return []

#     if hasattr(findings, "to_dict"):

#         try:

#             findings = findings.to_dict(
#                 orient="records"
#             )

#         except Exception:
#             pass

#     if isinstance(findings, dict):
#         findings = [findings]

#     if not isinstance(
#         findings,
#         (list, tuple),
#     ):
#         return []

#     return [
#         dict(item)
#         for item in findings
#         if isinstance(item, dict)
#     ]


# def normalize_actions(actions):
#     """
#     Normalize management actions into list of dictionaries.
#     """

#     if actions is None:
#         return []

#     if hasattr(actions, "to_dict"):

#         try:

#             actions = actions.to_dict(
#                 orient="records"
#             )

#         except Exception:
#             pass

#     if isinstance(actions, dict):
#         actions = [actions]

#     if not isinstance(
#         actions,
#         (list, tuple),
#     ):
#         return []

#     return [
#         dict(item)
#         for item in actions
#         if isinstance(item, dict)
#     ]


# # ================================================================
# # FINDING-SPECIFIC DESCRIPTION
# # ================================================================

# def get_finding_description(
#     finding,
#     rule="",
# ):
#     """
#     Return a meaningful human-readable description for the
#     finding.

#     The source finding may contain a generic description such as
#     "Automated control exception identified."

#     In that case, use a rule-specific description so that the
#     report overview is informative.
#     """

#     # ------------------------------------------------------------
#     # First try a genuinely specific source description.
#     # ------------------------------------------------------------

#     description = get_value(
#         finding,
#         [
#             "Finding_Description",
#             "Finding Description",
#             "Risk_Description",
#             "Risk Description",
#             "Condition",
#         ],
#         None,
#     )

#     generic_descriptions = {
#         "",
#         "automated control exception identified",
#         "automated control exception identified.",
#         "automated analytical exception identified",
#         "automated analytical exception identified.",
#         "management attention",
#         "management attention required",
#     }

#     if description is not None:

#         normalized = (
#             str(description)
#             .strip()
#             .lower()
#         )

#         if normalized not in generic_descriptions:

#             return str(
#                 description
#             )

#     # ------------------------------------------------------------
#     # Rule-specific descriptions.
#     # ------------------------------------------------------------

#     rule_key = str(
#         rule
#     ).strip().upper()

#     descriptions = {

#         "BR001": (
#             "Invoice value exceeds ₹50,000 and the "
#             "required E-Way Bill is missing."
#         ),

#         "BR002": (
#             "Manual transaction was recorded without "
#             "the required supervisor signoff."
#         ),

#         "BR003": (
#             "Potential duplicate transaction identified "
#             "within the defined duplicate-detection window."
#         ),

#         "BR004": (
#             "Transaction quantity differs from warehouse "
#             "stock quantity by more than the defined 5% "
#             "variance threshold."
#         ),

#         "BR005": (
#             "Weekend transaction was identified without "
#             "the required business justification."
#         ),

#         "BR006": (
#             "Entered GST amount does not match the "
#             "expected GST calculation."
#         ),

#         "BR007": (
#             "Vendor, GSTIN, state-code or GST filing-status "
#             "verification condition failed."
#         ),

#         "BR008": (
#             "ML Risk Score is at or above the defined "
#             "HIGH-risk threshold of 80."
#         ),

#         "BR010": (
#             "Discount exceeds the defined threshold and "
#             "the required CFO approval was not obtained."
#         ),

#         "BR013": (
#             "TDS is applicable and required, but the "
#             "required deduction was not recorded."
#         ),

#         "BR014": (
#             "Payment for an eligible Micro/Small MSME vendor "
#             "exceeds the applicable payment-time condition."
#         ),

#         "BR015": (
#             "ITC claimed does not match the amount reflected "
#             "in GSTR-2B."
#         ),

#         "BR016": (
#             "HSN validation status is not recorded as valid."
#         ),

#         "BR017": (
#             "Tax-type validation condition failed for "
#             "the transaction."
#         ),
#     }

#     if rule_key in descriptions:

#         return descriptions[
#             rule_key
#         ]

#     # ------------------------------------------------------------
#     # Final fallback.
#     # ------------------------------------------------------------

#     significance = get_value(
#         finding,
#         [
#             "Significance",
#             "Audit_Significance",
#         ],
#         None,
#     )

#     if significance is not None:

#         normalized = (
#             str(significance)
#             .strip()
#             .lower()
#         )

#         if normalized not in generic_descriptions:

#             return str(
#                 significance
#             )

#     return (
#         "Automated control exception identified."
#     )


# # ================================================================
# # CONTRIBUTION %
# # ================================================================

# def calculate_contribution(
#     affected_transactions,
#     total_rule_violations,
# ):
#     """
#     Contribution % =
#         affected transactions /
#         total individual rule-failure instances
#         × 100

#     This is intentionally not a unique-transaction percentage.
#     A transaction may violate more than one rule.
#     """

#     affected = safe_float(
#         affected_transactions,
#         0,
#     )

#     total = safe_float(
#         total_rule_violations,
#         0,
#     )

#     if total <= 0:
#         return None

#     return round(
#         (
#             affected / total
#         ) * 100,
#         2,
#     )



# # ================================================================
# # ROBUST REPORT VALUE LOOKUP
# # ================================================================

# def _normalize_key(key):
#     """Normalize dictionary keys for flexible metric lookup."""
#     return "".join(
#         ch.lower()
#         for ch in str(key)
#         if ch.isalnum()
#     )


# def get_report_value(metadata, risk_data, keys, default=None):
#     """
#     Read a report value from the current audit metadata/risk output.

#     The report may receive values either as flat keys or inside
#     nested dictionaries such as summary, risk_summary, metrics,
#     audit_data, etc. This helper keeps the report template tolerant
#     of those harmless structural differences without hardcoding
#     dataset-specific numbers.
#     """

#     if isinstance(keys, str):
#         keys = [keys]

#     wanted = {
#         _normalize_key(key)
#         for key in keys
#     }

#     sources = [metadata, risk_data]

#     # First: exact/normalized matches at the current dictionary level.
#     for source in sources:
#         if isinstance(source, dict):
#             for key, value in source.items():
#                 if _normalize_key(key) in wanted:
#                     if value is not None and value != "":
#                         return value

#     # Second: search nested dictionaries/lists.
#     visited = set()

#     def walk(obj, depth=0):
#         if depth > 5:
#             return None

#         if isinstance(obj, dict):
#             obj_id = id(obj)
#             if obj_id in visited:
#                 return None
#             visited.add(obj_id)

#             # Check this dictionary before going deeper.
#             for key, value in obj.items():
#                 if _normalize_key(key) in wanted:
#                     if value is not None and value != "":
#                         return value

#             for value in obj.values():
#                 result = walk(value, depth + 1)
#                 if result is not None:
#                     return result

#         elif isinstance(obj, (list, tuple)):
#             for item in obj:
#                 result = walk(item, depth + 1)
#                 if result is not None:
#                     return result

#         return None

#     for source in sources:
#         result = walk(source)
#         if result is not None:
#             return result

#     return default


# # ================================================================
# # CREATE REPORT
# # ================================================================

# def create_report(
#     output_path,
#     metadata,
#     risk_data,
#     findings,
#     management_actions,
#     narrative,
#     validation,
# ):
#     """
#     Generate the final Internal Audit Analytics Report.

#     IMPORTANT:
#     All current audit values come from the current metadata,
#     risk analysis and findings. No old reference-test audit
#     results are hardcoded into the report.
#     """

#     metadata = metadata or {}
#     risk_data = risk_data or {}
#     narrative = narrative or {}
#     validation = validation or {}

#     findings = normalize_findings(
#         findings
#     )

#     management_actions = normalize_actions(
#         management_actions
#     )

#     # ============================================================
#     # CURRENT AUDIT POPULATION
#     # ============================================================
#     #
#     # Read current values from the actual audit result first.
#     # These aliases also support nested summary/risk dictionaries.
#     # No dataset-specific result values are hardcoded here.
#     # ============================================================

#     current_population = safe_int(
#         get_report_value(
#             metadata,
#             risk_data,
#             [
#                 "report_population",
#                 "current_audit_population",
#                 "current_population",
#                 "audit_population",
#                 "total_transactions",
#                 "Total_Transactions",
#                 "Current Audit Population",
#             ],
#             0,
#         )
#     )

#     ca_fail = safe_int(
#         get_report_value(
#             metadata,
#             risk_data,
#             [
#                 "ca_fail",
#                 "ca_fail_transactions",
#                 "CA_FAIL",
#                 "CA_FAIL_Transactions",
#                 "CA Fail Transactions",
#             ],
#             0,
#         )
#     )

#     ca_pass = safe_int(
#         get_report_value(
#             metadata,
#             risk_data,
#             [
#                 "ca_pass",
#                 "ca_pass_transactions",
#                 "CA_PASS",
#                 "CA_PASS_Transactions",
#                 "CA Pass Transactions",
#             ],
#             0,
#         )
#     )

#     integrated_high = safe_int(
#         get_report_value(
#             metadata,
#             risk_data,
#             [
#                 "integrated_high",
#                 "integrated_high_risk",
#                 "Integrated_HIGH",
#                 "Integrated_High",
#                 "Integrated HIGH",
#             ],
#             0,
#         )
#     )

#     integrated_low = safe_int(
#         get_report_value(
#             metadata,
#             risk_data,
#             [
#                 "integrated_low",
#                 "integrated_low_risk",
#                 "Integrated_LOW",
#                 "Integrated_Low",
#                 "Integrated LOW",
#             ],
#             0,
#         )
#     )

#     ml_high = safe_int(
#         get_report_value(
#             metadata,
#             risk_data,
#             [
#                 "ml_high",
#                 "ml_high_risk",
#                 "ML_HIGH",
#                 "ML_High",
#                 "ML HIGH",
#             ],
#             0,
#         )
#     )

#     ml_normal = safe_int(
#         get_report_value(
#             metadata,
#             risk_data,
#             [
#                 "ml_normal",
#                 "ml_normal_risk",
#                 "ML_NORMAL",
#                 "ML_Normal",
#                 "ML Normal",
#             ],
#             0,
#         )
#     )

#     average_score = get_report_value(
#         metadata,
#         risk_data,
#         [
#             "average_ml_risk_score",
#             "average_risk_score",
#             "avg_ml_risk_score",
#             "Average_ML_Risk_Score",
#             "Average ML Risk Score",
#         ],
#         None,
#     )

#     rule_violations = safe_int(
#         get_report_value(
#             metadata,
#             risk_data,
#             [
#                 "rule_violations",
#                 "rule_failure_instances",
#                 "total_rule_violations",
#                 "CA_Rule_Failure_Instances",
#                 "Rule_Failure_Instances",
#                 "Individual CA Rule-Failure Instances",
#             ],
#             0,
#         )
#     )

#     active_findings = safe_int(
#         get_report_value(
#             metadata,
#             risk_data,
#             [
#                 "active_findings",
#                 "finding_count",
#                 "findings_count",
#                 "Active_Audit_Findings",
#                 "Active Findings",
#             ],
#             len(findings),
#         )
#     )

#     management_action_count = safe_int(
#         get_report_value(
#             metadata,
#             risk_data,
#             [
#                 "management_actions",
#                 "management_action_count",
#                 "management_actions_count",
#                 "Management_Action_Recommendations",
#                 "Management Action Recommendations",
#             ],
#             len(management_actions),
#         )
#     )

#     source_file = get_report_value(
#         metadata,
#         risk_data,
#         [
#             "source_file",
#             "dataset_name",
#             "filename",
#             "file_name",
#             "Source Dataset",
#         ],
#         "Uploaded dataset",
#     )

#     # ============================================================
#     # REFERENCE MODEL INFORMATION
#     # ============================================================

#     reference_training = get_report_value(
#         metadata,
#         risk_data,
#         [
#             "reference_training_population",
#             "reference_model_population",
#             "Reference_Training_Population",
#             "Reference Training Population",
#         ],
#         None,
#     )

#     reference_development = get_report_value(
#         metadata,
#         risk_data,
#         [
#             "reference_development_population",
#             "reference_model_development_population",
#             "Reference_Development_Population",
#             "Reference Development Population",
#         ],
#         None,
#     )

#     reference_test = get_report_value(
#         metadata,
#         risk_data,
#         [
#             "reference_test_population",
#             "reference_model_test_population",
#             "Reference_Test_Population",
#             "Reference Test Population",
#         ],
#         None,
#     )

#     model_name = get_report_value(
#         metadata,
#         risk_data,
#         [
#             "model_name",
#             "reference_model",
#             "ml_model",
#             "Reference ML Model",
#             "Reference Model",
#         ],
#         "Isolation Forest",
#     )

#     risk_score_scale = get_report_value(
#         metadata,
#         risk_data,
#         [
#             "risk_score_scale",
#             "Risk Score Scale",
#         ],
#         "0-100 percentile-based analytical score",
#     )

#     ml_threshold = safe_int(
#         get_report_value(
#             metadata,
#             risk_data,
#             [
#                 "ml_high_threshold",
#                 "risk_score_threshold",
#                 "high_risk_threshold",
#                 "ML_HIGH_Threshold",
#                 "ML HIGH Threshold",
#             ],
#             80,
#         )
#     )

#     # ============================================================
#     # DOCUMENT
#     # ============================================================

#     document = Document()

#     set_document_defaults(
#         document
#     )

#     # ============================================================
#     # COVER PAGE
#     # ============================================================

#     title = document.add_paragraph()

#     title.alignment = (
#         WD_ALIGN_PARAGRAPH.CENTER
#     )

#     run = title.add_run(
#         "INTERNAL AUDIT ANALYTICS REPORT"
#     )

#     run.bold = True
#     run.font.size = Pt(22)

#     subtitle = document.add_paragraph()

#     subtitle.alignment = (
#         WD_ALIGN_PARAGRAPH.CENTER
#     )

#     run = subtitle.add_run(
#         "Retail Transaction Risk & Compliance"
#     )

#     run.bold = True
#     run.font.size = Pt(15)

#     subtitle2 = document.add_paragraph()

#     subtitle2.alignment = (
#         WD_ALIGN_PARAGRAPH.CENTER
#     )

#     run = subtitle2.add_run(
#         "AI-Enabled Continuous Auditing and "
#         "Machine Learning Risk Assessment"
#     )

#     run.font.size = Pt(11)

#     document.add_paragraph()

#     cover_rows = [

#         (
#             "Report Type",
#             (
#                 "Internal Audit Analytics / "
#                 "Continuous Auditing Support"
#             ),
#         ),

#         (
#             "Audit Area",
#             "Retail Transaction Risk & Compliance",
#         ),

#         (
#             "Current Audit Population",
#             (
#                 f"{current_population:,} "
#                 f"transactions"
#             ),
#         ),

#         (
#             "Source Dataset",
#             str(source_file),
#         ),

#         (
#             "Reference ML Model",
#             str(model_name),
#         ),

#         (
#             "Report Status",
#             "Current Uploaded Dataset Audit",
#         ),

#         (
#             "Quality Control Status",
#             str(
#                 metadata.get(
#                     "qc_status",
#                     "PASSED",
#                 )
#             ),
#         ),
#     ]

#     add_two_column_table(
#         document,
#         cover_rows,
#     )

#     document.add_page_break()

#     # ============================================================
#     # 1. EXECUTIVE SUMMARY
#     # ============================================================

#     add_heading(
#         document,
#         "1. Executive Summary",
#         1,
#     )

#     ca_fail_pct = (
#         (
#             ca_fail
#             / current_population
#         )
#         * 100
#         if current_population
#         else 0
#     )

#     ca_pass_pct = (
#         (
#             ca_pass
#             / current_population
#         )
#         * 100
#         if current_population
#         else 0
#     )

#     executive_text = (
#         f"This internal audit analytics report presents "
#         f"the automated results for the current uploaded "
#         f"audit population of {current_population:,} "
#         f"transactions sourced from {source_file}. "
#         f"The continuous auditing analysis identified "
#         f"{ca_fail:,} CA FAIL transactions "
#         f"({format_percentage(ca_fail_pct)}) "
#         f"and {ca_pass:,} CA PASS transactions "
#         f"({format_percentage(ca_pass_pct)}). "
#         f"Machine learning risk scoring categorized "
#         f"{ml_high:,} transactions as ML HIGH and "
#         f"{ml_normal:,} as ML NORMAL."
#     )

#     add_body(
#         document,
#         executive_text,
#     )

#     integrated_text = (
#         f"The integrated risk assessment classified "
#         f"{integrated_high:,} transactions as Integrated "
#         f"HIGH and {integrated_low:,} as Integrated LOW. "
#         f"The analysis recorded {rule_violations:,} "
#         f"individual rule-failure instances across "
#         f"{active_findings} active findings. "
#         f"{management_action_count} corresponding "
#         f"management action recommendations were prepared. "
#         f"The generated-report validation status was "
#         f"{validation.get('status', 'NOT AVAILABLE')}."
#     )

#     add_body(
#         document,
#         integrated_text,
#     )

#     # ============================================================
#     # KEY METRICS
#     # ============================================================

#     add_heading(
#         document,
#         "Key Audit Metrics",
#         2,
#     )

#     table = document.add_table(
#         rows=1,
#         cols=2,
#     )

#     set_cell_text(
#         table.rows[0].cells[0],
#         "Audit Metric",
#         bold=True,
#     )

#     set_cell_text(
#         table.rows[0].cells[1],
#         "Value",
#         bold=True,
#     )

#     metrics = [

#         (
#             "Current Audit Population",
#             format_number(
#                 current_population
#             ),
#         ),

#         (
#             "CA FAIL Transactions",
#             format_number(
#                 ca_fail
#             ),
#         ),

#         (
#             "CA PASS Transactions",
#             format_number(
#                 ca_pass
#             ),
#         ),

#         (
#             "Integrated HIGH-Risk Classification",
#             format_number(
#                 integrated_high
#             ),
#         ),

#         (
#             "Integrated LOW-Risk Classification",
#             format_number(
#                 integrated_low
#             ),
#         ),

#         (
#             "ML HIGH-Risk Classification",
#             format_number(
#                 ml_high
#             ),
#         ),

#         (
#             "ML Normal-Risk Classification",
#             format_number(
#                 ml_normal
#             ),
#         ),

#         (
#             "Individual CA Rule-Failure Instances",
#             format_number(
#                 rule_violations
#             ),
#         ),

#         (
#             "Average ML Risk Score",
#             (
#                 f"{safe_float(average_score):.2f}"
#                 if average_score is not None
#                 else "N/A"
#             ),
#         ),

#         (
#             "Active Audit Findings",
#             format_number(
#                 active_findings
#             ),
#         ),

#         (
#             "Management Action Recommendations",
#             format_number(
#                 management_action_count
#             ),
#         ),
#     ]

#     for key, value in metrics:

#         cells = table.add_row().cells

#         set_cell_text(
#             cells[0],
#             key,
#         )

#         set_cell_text(
#             cells[1],
#             value,
#         )

#     style_table(
#         table,
#         widths=[
#             4.8,
#             2.5,
#         ],
#     )

#     # ============================================================
#     # 2. AUDIT SCOPE & BASIS
#     # ============================================================

#     add_heading(
#         document,
#         "2. Audit Scope & Basis",
#         1,
#     )

#     add_body(
#         document,
#         (
#             f"The audit scope is restricted to the current "
#             f"uploaded audit population of {current_population:,} "
#             f"transactions contained in {source_file}. "
#             "The frozen reference machine-learning model "
#             "was applied without retraining on the uploaded "
#             "dataset."
#         ),
#     )

#     add_body(
#         document,
#         (
#             "The current uploaded audit population is "
#             "reported separately from the populations used "
#             "to develop and evaluate the frozen reference "
#             "model. A newly uploaded dataset is not treated "
#             "as the original reference-model held-out test "
#             "population."
#         ),
#     )

#     add_heading(
#         document,
#         "Reference Model Population",
#         2,
#     )

#     reference_rows = [

#         (
#             "Reference Training Population",
#             (
#                 format_number(
#                     reference_training
#                 )
#                 if reference_training is not None
#                 else "Not available"
#             ),
#         ),

#         (
#             "Reference Development Population",
#             (
#                 format_number(
#                     reference_development
#                 )
#                 if reference_development is not None
#                 else "Not available"
#             ),
#         ),

#         (
#             "Reference Test Population",
#             (
#                 format_number(
#                     reference_test
#                 )
#                 if reference_test is not None
#                 else "Not available"
#             ),
#         ),
#     ]

#     add_two_column_table(
#         document,
#         reference_rows,
#     )

#     # ============================================================
#     # 3. AUDIT APPROACH & PROCEDURES
#     # ============================================================

#     add_heading(
#         document,
#         "3. Audit Approach & Procedures Performed",
#         1,
#     )

#     procedures = [

#         (
#             "Prepared and validated the transaction data "
#             "supplied in the current uploaded dataset."
#         ),

#         (
#             "Validated the uploaded dataset against the "
#             "required retail transaction schema and "
#             "feature definitions."
#         ),

#         (
#             "Applied the frozen reference machine-learning "
#             "model without retraining it on the uploaded "
#             "dataset."
#         ),

#         (
#             "Applied deterministic continuous-auditing rules "
#             "to the current audit population."
#         ),

#         (
#             "Converted machine-learning anomaly severity "
#             "into the validated 0–100 percentile-based "
#             "Risk_Score."
#         ),

#         (
#             f"Applied the validated ML risk threshold of "
#             f"Risk_Score >= {ml_threshold} for ML HIGH "
#             "classification."
#         ),

#         (
#             "Integrated ML risk indicators with continuous-"
#             "auditing rule exceptions to produce the final "
#             "integrated risk status."
#         ),

#         (
#             "Consolidated rule-level exceptions into the "
#             "audit finding register and generated recommended "
#             "corrective actions."
#         ),

#         (
#             "Performed deterministic reconciliation of "
#             "population counts, risk classifications, "
#             "findings, management actions and report metrics."
#         ),

#         (
#             "Generated the audit narrative through the "
#             "Agentic AI reporting layer and validated the "
#             "report against the source audit results."
#         ),
#     ]

#     for procedure in procedures:

#         add_bullet(
#             document,
#             procedure,
#         )

#     add_heading(
#         document,
#         "Audit Period",
#         2,
#     )

#     add_body(
#         document,
#         (
#             "Not specified in the supplied transaction "
#             "dataset. The report therefore does not assign "
#             "an accounting or financial year that is not "
#             "supported by source data."
#         ),
#     )

#     # ============================================================
#     # 4. OVERALL RISK ASSESSMENT
#     # ============================================================

#     add_heading(
#         document,
#         "4. Overall Risk Assessment",
#         1,
#     )

#     add_two_column_table(
#         document,
#         [

#             (
#                 "Overall Assessment",
#                 (
#                     "Automated exceptions identified; "
#                     "management review required"
#                 ),
#             ),

#             (
#                 "Current Audit Population",
#                 format_number(
#                     current_population
#                 ),
#             ),

#             (
#                 "Integrated HIGH",
#                 format_number(
#                     integrated_high
#                 ),
#             ),

#             (
#                 "Integrated LOW",
#                 format_number(
#                     integrated_low
#                 ),
#             ),

#             (
#                 "CA FAIL",
#                 format_number(
#                     ca_fail
#                 ),
#             ),

#             (
#                 "CA PASS",
#                 format_number(
#                     ca_pass
#                 ),
#             ),

#             (
#                 "ML HIGH",
#                 format_number(
#                     ml_high
#                 ),
#             ),

#             (
#                 "ML Normal",
#                 format_number(
#                     ml_normal
#                 ),
#             ),

#             (
#                 "Average ML Risk Score",
#                 (
#                     f"{safe_float(average_score):.2f}"
#                     if average_score is not None
#                     else "N/A"
#                 ),
#             ),
#         ],
#     )

#     add_heading(
#         document,
#         "Automated Risk Identification vs. Human Audit Judgment",
#         2,
#     )

#     add_body(
#         document,
#         (
#             "Automated Risk Identification: deterministic "
#             "continuous-auditing rules and machine-learning "
#             "analytics identify potential control exceptions "
#             "and statistical anomalies."
#         ),
#     )

#     add_body(
#         document,
#         (
#             "Human Audit Judgment: final determination requires "
#             "human review, contextual verification, supporting "
#             "evidence and management assessment."
#         ),
#     )

#     # ============================================================
#     # RISK DISTRIBUTION
#     # ============================================================

#     add_heading(
#         document,
#         "Risk Distribution",
#         2,
#     )

#     risk_table = document.add_table(
#         rows=1,
#         cols=3,
#     )

#     for index, header in enumerate(
#         [
#             "Final Risk Classification",
#             "Transaction Count",
#             "Percentage",
#         ]
#     ):

#         set_cell_text(
#             risk_table.rows[0].cells[index],
#             header,
#             bold=True,
#         )

#     for label, count in [

#         (
#             "HIGH",
#             integrated_high,
#         ),

#         (
#             "LOW",
#             integrated_low,
#         ),
#     ]:

#         cells = risk_table.add_row().cells

#         percentage = (
#             (
#                 count
#                 / current_population
#             )
#             * 100
#             if current_population
#             else 0
#         )

#         set_cell_text(
#             cells[0],
#             label,
#         )

#         set_cell_text(
#             cells[1],
#             format_number(
#                 count
#             ),
#         )

#         set_cell_text(
#             cells[2],
#             format_percentage(
#                 percentage
#             ),
#         )

#     total_cells = (
#         risk_table.add_row().cells
#     )

#     set_cell_text(
#         total_cells[0],
#         "TOTAL",
#         bold=True,
#     )

#     set_cell_text(
#         total_cells[1],
#         format_number(
#             integrated_high
#             + integrated_low
#         ),
#         bold=True,
#     )

#     set_cell_text(
#         total_cells[2],
#         "100.00%",
#         bold=True,
#     )

#     style_table(
#         risk_table,
#         widths=[
#             3.2,
#             2.0,
#             1.5,
#         ],
#     )

#     # ============================================================
#     # 5. KEY AUDIT FINDINGS
#     # ============================================================

#     add_heading(
#         document,
#         "5. Key Audit Findings",
#         1,
#     )

#     add_body(
#         document,
#         (
#             f"The continuous audit procedures identified "
#             f"{active_findings} active findings across the "
#             f"{current_population:,}-transaction current "
#             "audit population. These findings represent "
#             "automated control exceptions requiring human "
#             "verification."
#         ),
#     )

#     # ============================================================
#     # 5.1 FINDINGS OVERVIEW
#     # ============================================================

#     add_heading(
#         document,
#         "5.1 Findings Overview",
#         2,
#     )

#     findings_table = document.add_table(
#         rows=1,
#         cols=5,
#     )

#     headers = [

#         "Finding",

#         "Rule",

#         "Affected",

#         "Affected %",

#         "Finding Description",
#     ]

#     for index, header in enumerate(
#         headers
#     ):

#         set_cell_text(
#             findings_table.rows[0].cells[index],
#             header,
#             bold=True,
#             size=8,
#         )

#     for index, finding in enumerate(
#         findings,
#         start=1,
#     ):

#         finding_id = get_value(
#             finding,
#             [
#                 "Finding_ID",
#                 "Finding ID",
#                 "finding_id",
#                 "FindingID",
#             ],
#             f"F-{index:03d}",
#         )

#         rule = get_value(
#             finding,
#             [
#                 "Rule",
#                 "Rule_ID",
#                 "Rule ID",
#                 "rule",
#             ],
#             "",
#         )

#         affected = safe_int(
#             get_value(
#                 finding,
#                 [
#                     "Affected_Transactions",
#                     "Affected Transactions",
#                     "Affected_Txns",
#                     "Affected Txns",
#                 ],
#                 0,
#             )
#         )

#         affected_percentage = get_value(
#             finding,
#             [
#                 "Affected_Percentage",
#                 "Affected Percentage",
#                 "Affected %",
#             ],
#             None,
#         )

#         if affected_percentage is None:

#             affected_percentage = (
#                 (
#                     affected
#                     / current_population
#                 )
#                 * 100
#                 if current_population
#                 else 0
#             )

#         # ========================================================
#         # FIX:
#         # Use meaningful rule-specific description.
#         # ========================================================

#         description = get_finding_description(
#             finding,
#             rule,
#         )

#         cells = (
#             findings_table.add_row().cells
#         )

#         set_cell_text(
#             cells[0],
#             finding_id,
#             size=8,
#         )

#         set_cell_text(
#             cells[1],
#             rule,
#             size=8,
#         )

#         set_cell_text(
#             cells[2],
#             format_number(
#                 affected
#             ),
#             size=8,
#         )

#         set_cell_text(
#             cells[3],
#             format_percentage(
#                 affected_percentage
#             ),
#             size=8,
#         )

#         set_cell_text(
#             cells[4],
#             description,
#             size=8,
#         )

#     style_table(
#         findings_table,
#         widths=[
#             0.75,
#             0.65,
#             0.8,
#             0.85,
#             4.05,
#         ],
#     )

#     # ============================================================
#     # 5.2 DETAILED FINDINGS
#     # ============================================================

#     add_heading(
#         document,
#         "5.2 Detailed Findings",
#         2,
#     )

#     for index, finding in enumerate(
#         findings,
#         start=1,
#     ):

#         finding_id = get_value(
#             finding,
#             [
#                 "Finding_ID",
#                 "Finding ID",
#                 "finding_id",
#             ],
#             f"F-{index:03d}",
#         )

#         rule = get_value(
#             finding,
#             [
#                 "Rule",
#                 "Rule_ID",
#                 "Rule ID",
#             ],
#             "",
#         )

#         # Use the same meaningful description here.
#         description = get_finding_description(
#             finding,
#             rule,
#         )

#         affected = safe_int(
#             get_value(
#                 finding,
#                 [
#                     "Affected_Transactions",
#                     "Affected Transactions",
#                     "Affected_Txns",
#                     "Affected Txns",
#                 ],
#                 0,
#             )
#         )

#         affected_percentage = get_value(
#             finding,
#             [
#                 "Affected_Percentage",
#                 "Affected Percentage",
#                 "Affected %",
#             ],
#             None,
#         )

#         if affected_percentage is None:

#             affected_percentage = (
#                 (
#                     affected
#                     / current_population
#                 )
#                 * 100
#                 if current_population
#                 else 0
#             )

#         significance = get_value(
#             finding,
#             [
#                 "Significance",
#                 "Audit_Significance",
#             ],
#             "Automated analytical exception",
#         )

#         criteria = get_value(
#             finding,
#             [
#                 "Criteria",
#                 "Rule_Criteria",
#                 "Control_Criteria",
#             ],
#             (
#                 f"Exception condition defined by "
#                 f"automated rule {rule}."
#             ),
#         )

#         risk_impact = get_value(
#             finding,
#             [
#                 "Risk_Potential_Impact",
#                 "Risk / Potential Impact",
#                 "Potential_Impact",
#                 "Risk_Impact",
#             ],
#             (
#                 "The exception may indicate a control "
#                 "weakness or documentation/compliance issue. "
#                 "Actual business impact must be established "
#                 "through human audit review."
#             ),
#         )

#         root_cause = get_value(
#             finding,
#             [
#                 "Root_Cause_Assessment",
#                 "Root Cause Assessment",
#                 "Root_Cause",
#             ],
#             (
#                 "Not determined through automated analytics. "
#                 "Root cause requires management investigation "
#                 "and auditor validation."
#             ),
#         )

#         add_heading(
#             document,
#             (
#                 f"{finding_id} — {rule} — "
#                 f"{description}"
#             ),
#             3,
#         )

#         add_body(
#             document,
#             "Automated Risk Classification",
#             bold=True,
#         )

#         add_body(
#             document,
#             (
#                 f"Affected Population: "
#                 f"{affected:,} transactions "
#                 f"({format_percentage(affected_percentage)} "
#                 f"of the current audit population)"
#             ),
#         )

#         add_body(
#             document,
#             f"Audit Significance: {significance}",
#         )

#         add_body(
#             document,
#             f"Criteria: {criteria}",
#         )

#         add_body(
#             document,
#             (
#                 f"Risk / Potential Impact: "
#                 f"{risk_impact}"
#             ),
#         )

#         add_body(
#             document,
#             (
#                 f"Root Cause Assessment: "
#                 f"{root_cause}"
#             ),
#         )

#     add_body(
#         document,
#         (
#             "Note: The automated test results establish the "
#             "condition identified by the defined rule. Root "
#             "cause, actual business impact and final audit "
#             "disposition require supporting evidence and "
#             "human review."
#         ),
#     )

#     # ============================================================
#     # 5.3 DETAILED FINDING REGISTER
#     # ============================================================

#     add_heading(
#         document,
#         "5.3 Detailed Finding Register",
#         2,
#     )

#     register = document.add_table(
#         rows=1,
#         cols=7,
#     )

#     register_headers = [

#         "Finding ID",

#         "Rule",

#         "Finding Description",

#         "Affected Txns",

#         "Affected %",

#         "Contribution %",

#         "Significance",
#     ]

#     for index, header in enumerate(
#         register_headers
#     ):

#         set_cell_text(
#             register.rows[0].cells[index],
#             header,
#             bold=True,
#             size=8,
#         )

#     for index, finding in enumerate(
#         findings,
#         start=1,
#     ):

#         finding_id = get_value(
#             finding,
#             [
#                 "Finding_ID",
#                 "Finding ID",
#                 "finding_id",
#             ],
#             f"F-{index:03d}",
#         )

#         rule = get_value(
#             finding,
#             [
#                 "Rule",
#                 "Rule_ID",
#                 "Rule ID",
#             ],
#             "",
#         )

#         # ========================================================
#         # FIX:
#         # Use rule-specific description instead of generic text.
#         # ========================================================

#         description = get_finding_description(
#             finding,
#             rule,
#         )

#         affected = safe_int(
#             get_value(
#                 finding,
#                 [
#                     "Affected_Transactions",
#                     "Affected Transactions",
#                     "Affected_Txns",
#                     "Affected Txns",
#                 ],
#                 0,
#             )
#         )

#         affected_percentage = get_value(
#             finding,
#             [
#                 "Affected_Percentage",
#                 "Affected Percentage",
#                 "Affected %",
#             ],
#             None,
#         )

#         if affected_percentage is None:

#             affected_percentage = (
#                 (
#                     affected
#                     / current_population
#                 )
#                 * 100
#                 if current_population
#                 else 0
#             )

#         contribution = calculate_contribution(
#             affected,
#             rule_violations,
#         )

#         significance = get_value(
#             finding,
#             [
#                 "Significance",
#                 "Audit_Significance",
#             ],
#             "Automated analytical exception",
#         )

#         cells = (
#             register.add_row().cells
#         )

#         values = [

#             finding_id,

#             rule,

#             description,

#             format_number(
#                 affected
#             ),

#             format_percentage(
#                 affected_percentage
#             ),

#             (
#                 format_percentage(
#                     contribution
#                 )
#                 if contribution is not None
#                 else "N/A"
#             ),

#             significance,
#         ]

#         for cell, value in zip(
#             cells,
#             values,
#         ):

#             set_cell_text(
#                 cell,
#                 value,
#                 size=7,
#             )

#     style_table(
#         register,
#         widths=[
#             0.7,
#             0.55,
#             2.7,
#             0.8,
#             0.75,
#             0.85,
#             1.05,
#         ],
#     )

#     add_body(
#         document,
#         (
#             "Contribution % is calculated as affected "
#             "transactions divided by total individual "
#             "rule-failure instances. Because a single "
#             "transaction may violate multiple rules, "
#             "contribution percentages are not expected "
#             "to sum to 100%."
#         ),
#     )

#     # ============================================================
#     # 6. RISK ANALYSIS
#     # ============================================================

#     add_heading(
#         document,
#         "6. Risk Analysis",
#         1,
#     )

#     risk_text = (
#         f"Risk_Score is a percentile-based metric ranging "
#         f"from 0 to 100, where ML HIGH is defined as a score "
#         f"of {ml_threshold} or greater. It is an analytical "
#         "indicator and does not represent a probability, "
#         "confidence measure, monetary value or estimate of "
#         "financial loss."
#     )

#     add_body(
#         document,
#         risk_text,
#     )

#     if average_score is not None:

#         add_body(
#             document,
#             (
#                 f"The current population exhibited an average "
#                 f"ML Risk Score of "
#                 f"{safe_float(average_score):.2f}."
#             ),
#         )

#     add_body(
#         document,
#         (
#             f"The analytical engine logged "
#             f"{rule_violations:,} rule-failure instances. "
#             "This figure measures total rule-level exception "
#             "events rather than unique transactions, because "
#             "an individual transaction may violate multiple "
#             "rules."
#         ),
#     )

#     add_body(
#         document,
#         (
#             f"The {active_findings} active automated findings "
#             "represent risk indicators and automated "
#             "analytical control exceptions. Root cause was "
#             "not determined through automated analytics and "
#             "requires management investigation and auditor "
#             "validation."
#         ),
#     )

#     # ============================================================
#     # 7. MANAGEMENT ACTION PLAN
#     # ============================================================

#     add_heading(
#         document,
#         "7. Recommended Corrective Action Plan",
#         1,
#     )

#     add_body(
#         document,
#         (
#             "The following actions are recommendations for "
#             "management consideration. They represent proposed "
#             "remediation steps and should not be interpreted "
#             "as completed remediation or as management responses."
#         ),
#     )

#     action_table = document.add_table(
#         rows=1,
#         cols=7,
#     )

#     action_headers = [

#         "Finding ID",

#         "Rule",

#         "Affected Txns",

#         "Affected %",

#         "Priority",

#         "Responsible Function",

#         "Recommended Corrective Action",
#     ]

#     for index, header in enumerate(
#         action_headers
#     ):

#         set_cell_text(
#             action_table.rows[0].cells[index],
#             header,
#             bold=True,
#             size=8,
#         )

#     # ============================================================
#     # FINDING LOOKUP
#     # ============================================================

#     finding_lookup = {}

#     for finding in findings:

#         finding_id = get_value(
#             finding,
#             [
#                 "Finding_ID",
#                 "Finding ID",
#                 "finding_id",
#             ],
#             "",
#         )

#         if finding_id:

#             finding_lookup[
#                 str(finding_id)
#             ] = finding

#     # ============================================================
#     # FALLBACK MANAGEMENT ACTIONS
#     # ============================================================

#     if not management_actions:

#         for index, finding in enumerate(
#             findings,
#             start=1,
#         ):

#             finding_id = get_value(
#                 finding,
#                 [
#                     "Finding_ID",
#                     "Finding ID",
#                     "finding_id",
#                 ],
#                 f"F-{index:03d}",
#             )

#             rule = get_value(
#                 finding,
#                 [
#                     "Rule",
#                     "Rule_ID",
#                     "Rule ID",
#                 ],
#                 "",
#             )

#             management_actions.append(
#                 {
#                     "Finding_ID": finding_id,

#                     "Rule": rule,

#                     "Affected_Transactions": (
#                         get_value(
#                             finding,
#                             [
#                                 "Affected_Transactions",
#                                 "Affected Transactions",
#                                 "Affected_Txns",
#                                 "Affected Txns",
#                             ],
#                             0,
#                         )
#                     ),

#                     "Affected_Percentage": (
#                         get_value(
#                             finding,
#                             [
#                                 "Affected_Percentage",
#                                 "Affected Percentage",
#                                 "Affected %",
#                             ],
#                             None,
#                         )
#                     ),

#                     "Priority": (
#                         get_value(
#                             finding,
#                             [
#                                 "Priority",
#                                 "Risk_Priority",
#                                 "Risk Priority",
#                             ],
#                             "Management attention",
#                         )
#                     ),

#                     "Responsible_Function": (
#                         "Relevant Process Owner"
#                     ),

#                     "Recommended_Corrective_Action": (
#                         "Investigate the identified "
#                         "exception, validate supporting "
#                         "evidence and implement corrective "
#                         "controls where required."
#                     ),
#                 }
#             )

#     # ============================================================
#     # MANAGEMENT ACTION TABLE
#     # ============================================================

#     for action in management_actions:

#         finding_id = get_value(
#             action,
#             [
#                 "Finding_ID",
#                 "Finding ID",
#                 "finding_id",
#             ],
#             "",
#         )

#         source_finding = (
#             finding_lookup.get(
#                 str(finding_id),
#                 {},
#             )
#         )

#         rule = get_value(
#             action,
#             [
#                 "Rule",
#                 "Rule_ID",
#                 "Rule ID",
#             ],
#             get_value(
#                 source_finding,
#                 [
#                     "Rule",
#                     "Rule_ID",
#                     "Rule ID",
#                 ],
#                 "",
#             ),
#         )

#         affected = get_value(
#             action,
#             [
#                 "Affected_Transactions",
#                 "Affected Transactions",
#                 "Affected_Txns",
#                 "Affected Txns",
#             ],
#             get_value(
#                 source_finding,
#                 [
#                     "Affected_Transactions",
#                     "Affected Transactions",
#                     "Affected_Txns",
#                     "Affected Txns",
#                 ],
#                 0,
#             ),
#         )

#         affected = safe_int(
#             affected,
#             0,
#         )

#         affected_percentage = get_value(
#             action,
#             [
#                 "Affected_Percentage",
#                 "Affected Percentage",
#                 "Affected %",
#             ],
#             get_value(
#                 source_finding,
#                 [
#                     "Affected_Percentage",
#                     "Affected Percentage",
#                     "Affected %",
#                 ],
#                 None,
#             ),
#         )

#         if affected_percentage is None:

#             affected_percentage = (
#                 (
#                     affected
#                     / current_population
#                 )
#                 * 100
#                 if current_population
#                 else 0
#             )

#         priority = get_value(
#             action,
#             [
#                 "Priority",
#                 "Risk_Priority",
#                 "Risk Priority",
#             ],
#             get_value(
#                 source_finding,
#                 [
#                     "Priority",
#                     "Risk_Priority",
#                     "Risk Priority",
#                 ],
#                 "Management attention",
#             ),
#         )

#         responsible_function = get_value(
#             action,
#             [
#                 "Responsible_Function",
#                 "Responsible Function",
#                 "responsible_function",
#                 "Owner",
#                 "owner",
#             ],
#             None,
#         )

#         if not responsible_function:

#             responsible_function = (
#                 "Relevant Process Owner"
#             )

#         corrective_action = get_value(
#             action,
#             [
#                 "Recommended_Corrective_Action",
#                 "Recommended Corrective Action",
#                 "Corrective_Action",
#                 "Corrective Action",
#                 "Management_Action",
#                 "Management Action",
#             ],
#             None,
#         )

#         if not corrective_action:

#             corrective_action = (
#                 "Investigate the identified exception, "
#                 "validate supporting evidence and implement "
#                 "corrective controls where required."
#             )

#         cells = (
#             action_table.add_row().cells
#         )

#         values = [

#             finding_id,

#             rule,

#             format_number(
#                 affected
#             ),

#             format_percentage(
#                 affected_percentage
#             ),

#             priority,

#             responsible_function,

#             corrective_action,
#         ]

#         for cell, value in zip(
#             cells,
#             values,
#         ):

#             set_cell_text(
#                 cell,
#                 value,
#                 size=7,
#             )

#     style_table(
#         action_table,
#         widths=[
#             0.7,
#             0.55,
#             0.75,
#             0.7,
#             0.9,
#             1.25,
#             3.0,
#         ],
#     )

#     # ============================================================
#     # 7.1 MANAGEMENT ACCOUNTABILITY
#     # ============================================================

#     add_heading(
#         document,
#         "7.1 Management Accountability Note",
#         2,
#     )

#     add_body(
#         document,
#         (
#             "Responsible functions shown in the action plan "
#             "identify the business area best positioned to "
#             "investigate or remediate the corresponding "
#             "exception. Target dates, management responses "
#             "and closure status are not supplied by the "
#             "automated audit dataset and therefore are not "
#             "fabricated in this report."
#         ),
#     )

#     # ============================================================
#     # 8. OVERALL ASSESSMENT & CONCLUSION
#     # ============================================================

#     add_heading(
#         document,
#         "8. Overall Assessment & Conclusion",
#         1,
#     )

#     conclusion_text = (
#         f"The automated analytics performed on the "
#         f"{current_population:,} transactions in the current "
#         f"audit population identified "
#         f"{integrated_high:,} Integrated HIGH classifications "
#         f"and {rule_violations:,} individual rule-failure "
#         f"instances across {active_findings} active findings. "
#         "These results represent automated analytical "
#         "exceptions requiring human review and evidence-based "
#         "assessment."
#     )

#     add_body(
#         document,
#         conclusion_text,
#     )

#     add_body(
#         document,
#         (
#             "Audit Disposition: Automated findings require "
#             "management investigation and human audit "
#             "verification before any final determination "
#             "is made."
#         ),
#     )

#     # ============================================================
#     # 9. IMPORTANT LIMITATIONS
#     # ============================================================

#     add_heading(
#         document,
#         "9. Important Limitations",
#         1,
#     )

#     limitation_text = (
#         f"The analysis covers the {current_population:,} "
#         "transactions supplied in the current uploaded "
#         "dataset. The frozen reference ML model was applied "
#         "without retraining on the uploaded data. "
#         f"The Risk_Score is a 0–100 percentile-based "
#         f"analytical score, with Risk_Score >= {ml_threshold} "
#         "defining ML HIGH; it is not a probability, confidence "
#         "measure, monetary amount or estimate of impact. "
#         "Root cause and business impact were not determined "
#         "by the automated analytics."
#     )

#     add_body(
#         document,
#         limitation_text,
#     )

#     reference_limitation_parts = []

#     if reference_training is not None:

#         reference_limitation_parts.append(
#             f"The reference model training population "
#             f"contained {int(reference_training):,} transactions."
#         )

#     if reference_development is not None:

#         reference_limitation_parts.append(
#             f"The reference development population contained "
#             f"{int(reference_development):,} transactions."
#         )

#     if reference_test is not None:

#         reference_limitation_parts.append(
#             f"The original reference test population contained "
#             f"{int(reference_test):,} transactions."
#         )

#     if reference_limitation_parts:

#         add_body(
#             document,
#             " ".join(
#                 reference_limitation_parts
#             ),
#         )

#     add_body(
#         document,
#         (
#             "The percentile-based Risk_Score is calculated "
#             "within the current analyzed population and "
#             "should therefore not be interpreted as an "
#             "absolute probability or as directly comparable "
#             "across datasets."
#         ),
#     )

#     add_body(
#         document,
#         (
#             "No audit period was supplied in the source "
#             "metadata. Recommended actions remain subject "
#             "to management evaluation and human audit review."
#         ),
#     )

#     # ============================================================
#     # 10. AI / AGENTIC AUDIT METHODOLOGY
#     # ============================================================

#     add_heading(
#         document,
#         "10. AI / Agentic Audit Methodology",
#         1,
#     )

#     agent_table = document.add_table(
#         rows=1,
#         cols=2,
#     )

#     set_cell_text(
#         agent_table.rows[0].cells[0],
#         "Agent",
#         bold=True,
#     )

#     set_cell_text(
#         agent_table.rows[0].cells[1],
#         "Responsibility",
#         bold=True,
#     )

#     agent_rows = [

#         (
#             "Planner Agent",
#             (
#                 "Plans the sequence of audit analysis and "
#                 "report-generation tasks."
#             ),
#         ),

#         (
#             "Data Agent",
#             (
#                 "Processes the current uploaded dataset "
#                 "through the validated audit engine and "
#                 "supplies the resulting audit data to "
#                 "downstream agents."
#             ),
#         ),

#         (
#             "Risk Agent",
#             (
#                 "Analyzes the validated integrated-risk "
#                 "and ML-risk results."
#             ),
#         ),

#         (
#             "Findings Agent",
#             (
#                 "Analyzes active audit findings and prepares "
#                 "associated management action recommendations."
#             ),
#         ),

#         (
#             "Report Writer Agent",
#             (
#                 "Uses the LLM when available to generate "
#                 "professional audit narrative while "
#                 "preserving validated numerical results."
#             ),
#         ),

#         (
#             "Validation Agent",
#             (
#                 "Checks generated report data against "
#                 "validated source results before finalization."
#             ),
#         ),
#     ]

#     for agent, responsibility in agent_rows:

#         cells = (
#             agent_table.add_row().cells
#         )

#         set_cell_text(
#             cells[0],
#             agent,
#         )

#         set_cell_text(
#             cells[1],
#             responsibility,
#         )

#     style_table(
#         agent_table,
#         widths=[
#             1.8,
#             5.3,
#         ],
#     )

#     add_heading(
#         document,
#         "Report Validation Status",
#         2,
#     )

#     add_two_column_table(
#         document,
#         [

#             (
#                 "Validation Status",
#                 validation.get(
#                     "status",
#                     "NOT AVAILABLE",
#                 ),
#             ),

#             (
#                 "Validation Errors",
#                 format_number(
#                     len(
#                         validation.get(
#                             "errors",
#                             [],
#                         )
#                         or []
#                     )
#                 ),
#             ),

#             (
#                 "Validation Warnings",
#                 format_number(
#                     len(
#                         validation.get(
#                             "warnings",
#                             [],
#                         )
#                         or []
#                     )
#                 ),
#             ),
#         ],
#     )

#     # ============================================================
#     # 11. REPORT BASIS & APPENDIX
#     # ============================================================

#     add_heading(
#         document,
#         "11. Report Basis & Appendix",
#         1,
#     )

#     add_body(
#         document,
#         (
#             "Source of Truth: Numerical results in this report "
#             "are derived from validated audit outputs produced "
#             "by the existing machine-learning and continuous-"
#             "auditing engine."
#         ),
#     )

#     add_two_column_table(
#         document,
#         [

#             (
#                 "Current Audit Population",
#                 (
#                     f"{current_population:,} "
#                     "transactions"
#                 ),
#             ),

#             (
#                 "Source Dataset",
#                 str(source_file),
#             ),

#             (
#                 "Reference Model",
#                 str(model_name),
#             ),

#             (
#                 "Reference Training Population",
#                 (
#                     format_number(
#                         reference_training
#                     )
#                     if reference_training is not None
#                     else "Not available"
#                 ),
#             ),

#             (
#                 "Reference Development Population",
#                 (
#                     format_number(
#                         reference_development
#                     )
#                     if reference_development is not None
#                     else "Not available"
#                 ),
#             ),

#             (
#                 "Reference Test Population",
#                 (
#                     format_number(
#                         reference_test
#                     )
#                     if reference_test is not None
#                     else "Not available"
#                 ),
#             ),

#             (
#                 "Risk Score Scale",
#                 str(
#                     risk_score_scale
#                 ),
#             ),

#             (
#                 "ML HIGH Threshold",
#                 f"Risk_Score >= {ml_threshold}",
#             ),

#             (
#                 "Quality Control",
#                 str(
#                     metadata.get(
#                         "qc_status",
#                         "PASSED",
#                     )
#                 ),
#             ),

#             (
#                 "Generated Report Validation",
#                 str(
#                     validation.get(
#                         "status",
#                         "NOT AVAILABLE",
#                     )
#                 ),
#             ),
#         ],
#     )

#     # ============================================================
#     # 11.1 RULE CATALOGUE
#     # ============================================================

#     add_heading(
#         document,
#         "11.1 Rule Catalogue & Automated Test Criteria",
#         2,
#     )

#     rule_rows = [

#         (
#             "BR-001",
#             "High-value transaction with missing E-Way Bill",
#             "> ₹50,000 and EWB missing",
#         ),

#         (
#             "BR-002",
#             "Manual transaction without supervisor signoff",
#             "Manual entry and supervisor signoff absent",
#         ),

#         (
#             "BR-003",
#             "Potential duplicate transaction",
#             "Potential duplicate within defined 24-hour condition",
#         ),

#         (
#             "BR-004",
#             "Warehouse quantity mismatch",
#             "Absolute quantity variance exceeds 5% of warehouse stock",
#         ),

#         (
#             "BR-005",
#             "Weekend transaction without justification",
#             "Weekend transaction and justification not provided",
#         ),

#         (
#             "BR-006",
#             "GST calculation discrepancy",
#             "GST amount differs from Base Amount × GST Rate beyond ₹0.01 tolerance",
#         ),

#         (
#             "BR-007",
#             "Vendor / GSTIN verification",
#             "Vendor/GSTIN/state-code/filing validation condition not fully satisfied",
#         ),

#         (
#             "BR-008",
#             "ML risk-score threshold",
#             f"Risk_Score >= {ml_threshold}",
#         ),

#         (
#             "BR-010",
#             "Discount approval control",
#             "Discount > 30% and CFO approval not obtained",
#         ),

#         (
#             "BR-013",
#             "TDS compliance",
#             "TDS applicable and required but not deducted",
#         ),

#         (
#             "BR-014",
#             "MSME payment timeliness",
#             "Eligible Micro/Small MSME payment exceeds applicable 15/45-day condition",
#         ),

#         (
#             "BR-015",
#             "ITC / GSTR-2B mismatch",
#             "ITC mismatch amount > 0",
#         ),

#         (
#             "BR-016",
#             "HSN validation",
#             "HSN validation status is not valid",
#         ),

#         (
#             "BR-017",
#             "Tax type validation",
#             "Tax-type validation condition fails",
#         ),
#     ]

#     rule_table = document.add_table(
#         rows=1,
#         cols=3,
#     )

#     for index, header in enumerate(
#         [
#             "Rule",
#             "Control Test",
#             "Automated Failure Condition",
#         ]
#     ):

#         set_cell_text(
#             rule_table.rows[0].cells[index],
#             header,
#             bold=True,
#             size=8,
#         )

#     for rule, control, condition in rule_rows:

#         cells = (
#             rule_table.add_row().cells
#         )

#         set_cell_text(
#             cells[0],
#             rule,
#             size=8,
#         )

#         set_cell_text(
#             cells[1],
#             control,
#             size=8,
#         )

#         set_cell_text(
#             cells[2],
#             condition,
#             size=8,
#         )

#     style_table(
#         rule_table,
#         widths=[
#             0.7,
#             2.5,
#             3.9,
#         ],
#     )

#     add_body(
#         document,
#         (
#             "Rule criteria above reproduce the automated "
#             "conditions documented in the source project. "
#             "They are presented as analytics test criteria, "
#             "not as independent legal opinions. BR-009, "
#             "BR-011 and BR-012 were inactive and were not "
#             "included in the active finding population."
#         ),
#     )

#     # ============================================================
#     # 11.2 VALIDATION RESULTS
#     # ============================================================

#     add_heading(
#         document,
#         "11.2 Validation Results",
#         2,
#     )

#     validation_table = document.add_table(
#         rows=1,
#         cols=2,
#     )

#     set_cell_text(
#         validation_table.rows[0].cells[0],
#         "Validation Item",
#         bold=True,
#     )

#     set_cell_text(
#         validation_table.rows[0].cells[1],
#         "Result",
#         bold=True,
#     )

#     validation_rows = [

#         (
#             "Generated report validation status",
#             validation.get(
#                 "status",
#                 "NOT AVAILABLE",
#             ),
#         ),

#         (
#             "Validation errors",
#             len(
#                 validation.get(
#                     "errors",
#                     [],
#                 )
#                 or []
#             ),
#         ),

#         (
#             "Validation warnings",
#             len(
#                 validation.get(
#                     "warnings",
#                     [],
#                 )
#                 or []
#             ),
#         ),

#         (
#             "Current audit population",
#             format_number(
#                 current_population
#             ),
#         ),

#         (
#             "Current finding count",
#             format_number(
#                 active_findings
#             ),
#         ),
#     ]

#     for key, value in validation_rows:

#         cells = (
#             validation_table.add_row().cells
#         )

#         set_cell_text(
#             cells[0],
#             key,
#         )

#         set_cell_text(
#             cells[1],
#             value,
#         )

#     style_table(
#         validation_table,
#         widths=[
#             4.5,
#             2.5,
#         ],
#     )

#     # ============================================================
#     # 11.3 HUMAN REVIEW
#     # ============================================================

#     add_heading(
#         document,
#         "11.3 Human Review & Approval",
#         2,
#     )

#     add_body(
#         document,
#         (
#             "This report is an automated audit-analytics "
#             "deliverable. Before use as a formal internal-"
#             "audit communication, an authorized auditor "
#             "should review the underlying evidence, validate "
#             "the applicability of each rule, assess root "
#             "cause and impact, obtain management responses, "
#             "agree target dates where applicable, and approve "
#             "the final report."
#         ),
#     )

#     # ============================================================
#     # FINAL SAVE
#     # ============================================================

#     output_path = Path(
#         output_path
#     )

#     output_path.parent.mkdir(
#         parents=True,
#         exist_ok=True,
#     )

#     document.save(
#         str(output_path)
#     )

#     return str(
#         output_path
#     )

from copy import deepcopy
import os
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


# ================================================================
# BASIC HELPERS
# ================================================================

def safe_int(value, default=0):
    try:
        if value is None:
            return default
        return int(value)
    except Exception:
        return default


def safe_float(value, default=0.0):
    try:
        if value is None:
            return default
        return float(value)
    except Exception:
        return default


def format_number(value):
    try:
        return f"{int(value):,}"
    except Exception:
        return str(value)


def format_percentage(value):
    try:
        return f"{float(value):.2f}%"
    except Exception:
        return "N/A"


def format_currency_text(text):
    """
    Normalize currency formatting in all generated report text.

    Presentation-only cleanup. It does not change calculations,
    counts, risk scores, rule results, or source data.
    """
    if text is None:
        return text

    text = str(text)

    # First normalize misplaced currency symbols.
    text = re.sub(r"(?i)\\bexceeds\\s+50,000\\s*₹", "exceeds ₹50,000", text)
    text = re.sub(r"(?i)\\bexceeds\\s+50000\\s*₹", "exceeds ₹50,000", text)
    text = re.sub(r"(?i)\\bexceeds\\s+₹\\s*50,000\\b", "exceeds ₹50,000", text)
    text = re.sub(r"(?i)\\bexceeds\\s+₹\\s*50000\\b", "exceeds ₹50,000", text)

    text = re.sub(r"(?i)\\bBill\\s*>\\s*50,000\\s*₹", "Bill > ₹50,000", text)
    text = re.sub(r"(?i)\\bBill\\s*>\\s*50000\\s*₹", "Bill > ₹50,000", text)
    text = re.sub(r"(?i)\\bBill\\s*>\\s*₹\\s*50,000\\b", "Bill > ₹50,000", text)
    text = re.sub(r"(?i)\\bBill\\s*>\\s*₹\\s*50000\\b", "Bill > ₹50,000", text)

    text = re.sub(r"(?<!₹)\\b50,000\\s*₹", "₹50,000", text)
    text = re.sub(r"(?<!₹)\\b50000\\s*₹", "₹50,000", text)
    text = re.sub(r"₹\\s+50,000\\b", "₹50,000", text)
    text = re.sub(r"₹\\s+50000\\b", "₹50,000", text)

    # Remove stray currency symbols at the end of non-currency phrases,
    # but preserve valid currency values such as ₹0.01.
    text = re.sub(r"(?<=\\d)\\s+₹(?=\\s|[.,;:]|$)", "", text)

    # Specific known catalogue cleanup.
    text = text.replace("beyond 0.01 tolerance ₹", "beyond ₹0.01 tolerance")
    text = text.replace("0.01 tolerance ₹", "₹0.01 tolerance")

    # Remove accidental duplicated symbols.
    text = text.replace("₹₹", "₹")

    return text


def get_value(record, keys, default=""):
    """
    Return the first meaningful value from a dictionary.

    Empty strings, None and NaN are treated as missing.
    """

    if not isinstance(record, dict):
        return default

    for key in keys:

        if key not in record:
            continue

        value = record[key]

        if value is None:
            continue

        try:
            if value != value:
                continue
        except Exception:
            pass

        if isinstance(value, str):
            if not value.strip():
                continue

        return value

    return default


# ================================================================
# DOCUMENT FORMATTING
# ================================================================

def set_cell_shading(cell, fill):
    """
    Set background shading for a table cell.
    """

    tc_pr = cell._tc.get_or_add_tcPr()

    shd = tc_pr.find(qn("w:shd"))

    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)

    shd.set(
        qn("w:fill"),
        fill,
    )


def set_cell_text(
    cell,
    text,
    bold=False,
    size=9,
):
    """
    Safely populate a table cell.
    """

    cell.text = ""

    paragraph = cell.paragraphs[0]

    paragraph.alignment = (
        WD_ALIGN_PARAGRAPH.LEFT
    )

    run = paragraph.add_run(
        "" if text is None else format_currency_text(text)
    )

    run.bold = bold
    run.font.size = Pt(size)

    cell.vertical_alignment = (
        WD_CELL_VERTICAL_ALIGNMENT.CENTER
    )


def style_table(
    table,
    widths=None,
):
    """
    Apply consistent professional formatting to tables.
    """

    table.style = "Table Grid"

    if widths:

        table.autofit = False

        for row in table.rows:

            for index, width in enumerate(widths):

                if index < len(row.cells):

                    row.cells[index].width = (
                        Inches(width)
                    )

    if table.rows:

        for cell in table.rows[0].cells:

            set_cell_shading(
                cell,
                "D9EAF7",
            )

            for paragraph in cell.paragraphs:

                for run in paragraph.runs:

                    run.bold = True
                    run.font.size = Pt(9)


def add_heading(
    document,
    text,
    level=1,
):
    """
    Add formatted report heading.
    """

    paragraph = document.add_paragraph()

    run = paragraph.add_run(
        format_currency_text(text)
    )

    run.bold = True

    if level == 1:

        run.font.size = Pt(15)

        paragraph.paragraph_format.space_before = (
            Pt(12)
        )

        paragraph.paragraph_format.space_after = (
            Pt(6)
        )

    elif level == 2:

        run.font.size = Pt(12)

        paragraph.paragraph_format.space_before = (
            Pt(9)
        )

        paragraph.paragraph_format.space_after = (
            Pt(4)
        )

    else:

        run.font.size = Pt(10)

    return paragraph


def add_body(
    document,
    text,
    bold=False,
):
    """
    Add normal report paragraph.
    """

    paragraph = document.add_paragraph()

    paragraph.alignment = (
        WD_ALIGN_PARAGRAPH.JUSTIFY
    )

    run = paragraph.add_run(
        "" if text is None else format_currency_text(text)
    )

    run.font.size = Pt(10)
    run.bold = bold

    paragraph.paragraph_format.space_after = (
        Pt(5)
    )

    return paragraph


def add_bullet(
    document,
    text,
):
    """
    Add bullet-point paragraph.
    """

    paragraph = document.add_paragraph(
        style="List Bullet"
    )

    run = paragraph.add_run(
        "" if text is None else format_currency_text(text)
    )

    run.font.size = Pt(10)

    return paragraph


def add_page_number(paragraph):
    """
    Add dynamic Word PAGE field.
    """

    run = paragraph.add_run()

    fld_char1 = OxmlElement(
        "w:fldChar"
    )

    fld_char1.set(
        qn("w:fldCharType"),
        "begin",
    )

    instr_text = OxmlElement(
        "w:instrText"
    )

    instr_text.set(
        qn("xml:space"),
        "preserve",
    )

    instr_text.text = "PAGE"

    fld_char2 = OxmlElement(
        "w:fldChar"
    )

    fld_char2.set(
        qn("w:fldCharType"),
        "end",
    )

    run._r.append(
        fld_char1
    )

    run._r.append(
        instr_text
    )

    run._r.append(
        fld_char2
    )


def configure_section(
    section,
    landscape=False,
):
    """
    Configure page orientation and margins.
    """

    if landscape:

        section.orientation = (
            WD_ORIENT.LANDSCAPE
        )

        section.page_width = Inches(11)
        section.page_height = Inches(8.5)

    else:

        section.orientation = (
            WD_ORIENT.PORTRAIT
        )

        section.page_width = Inches(8.5)
        section.page_height = Inches(11)

    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)


def configure_footer(section):
    """
    Configure confidential footer and page number.
    """

    footer = section.footer

    paragraph = footer.paragraphs[0]

    paragraph.alignment = (
        WD_ALIGN_PARAGRAPH.CENTER
    )

    paragraph.text = (
        "CONFIDENTIAL — INTERNAL AUDIT USE | Page "
    )

    for run in paragraph.runs:

        run.font.size = Pt(8)

    add_page_number(
        paragraph
    )


def set_document_defaults(document):
    """
    Set document-wide defaults.
    """

    styles = document.styles

    normal = styles["Normal"]

    normal.font.name = "Arial"
    normal.font.size = Pt(10)

    for section in document.sections:

        configure_section(
            section
        )

        configure_footer(
            section
        )


# ================================================================
# NARRATIVE NORMALIZATION
# ================================================================

def normalize_narrative_text(text):
    """
    Clean minor narrative inconsistencies.
    """

    if text is None:
        return ""

    text = str(text)

    replacements = {

        "final final held-out":
            "held-out",

        "final final":
            "final",

        "exceeds 50,000 ₹":
            "exceeds ₹50,000",

        "Bill > 50,000 ₹":
            "Bill > ₹50,000",

    }

    for old, new in replacements.items():

        text = text.replace(
            old,
            new,
        )

    return format_currency_text(text)


# ================================================================
# GENERIC TABLE
# ================================================================

def add_two_column_table(
    document,
    rows,
):
    """
    Create a simple two-column Item / Value table.
    """

    table = document.add_table(
        rows=1,
        cols=2,
    )

    set_cell_text(
        table.rows[0].cells[0],
        "Item",
        bold=True,
    )

    set_cell_text(
        table.rows[0].cells[1],
        "Value",
        bold=True,
    )

    for key, value in rows:

        cells = table.add_row().cells

        set_cell_text(
            cells[0],
            key,
        )

        set_cell_text(
            cells[1],
            value,
        )

    style_table(
        table,
        widths=[
            2.8,
            4.8,
        ],
    )

    return table


# ================================================================
# FINDING / ACTION NORMALIZATION
# ================================================================

def normalize_findings(findings):
    """
    Normalize findings into list of dictionaries.
    """

    if findings is None:
        return []

    if hasattr(findings, "to_dict"):

        try:

            findings = findings.to_dict(
                orient="records"
            )

        except Exception:
            pass

    if isinstance(findings, dict):
        findings = [findings]

    if not isinstance(
        findings,
        (list, tuple),
    ):
        return []

    return [
        dict(item)
        for item in findings
        if isinstance(item, dict)
    ]


def normalize_actions(actions):
    """
    Normalize management actions into list of dictionaries.
    """

    if actions is None:
        return []

    if hasattr(actions, "to_dict"):

        try:

            actions = actions.to_dict(
                orient="records"
            )

        except Exception:
            pass

    if isinstance(actions, dict):
        actions = [actions]

    if not isinstance(
        actions,
        (list, tuple),
    ):
        return []

    return [
        dict(item)
        for item in actions
        if isinstance(item, dict)
    ]


# ================================================================
# FINDING-SPECIFIC DESCRIPTION
# ================================================================

def get_finding_description(
    finding,
    rule="",
):
    """
    Return a meaningful human-readable description for the
    finding.

    The source finding may contain a generic description such as
    "Automated control exception identified."

    In that case, use a rule-specific description so that the
    report overview is informative.
    """

    # ------------------------------------------------------------
    # First try a genuinely specific source description.
    # ------------------------------------------------------------

    description = get_value(
        finding,
        [
            "Finding_Description",
            "Finding Description",
            "Risk_Description",
            "Risk Description",
            "Condition",
        ],
        None,
    )

    generic_descriptions = {
        "",
        "automated control exception identified",
        "automated control exception identified.",
        "automated analytical exception identified",
        "automated analytical exception identified.",
        "management attention",
        "management attention required",
    }

    if description is not None:

        normalized = (
            str(description)
            .strip()
            .lower()
        )

        if normalized not in generic_descriptions:

            return format_currency_text(
                description
            )

    # ------------------------------------------------------------
    # Rule-specific descriptions.
    # ------------------------------------------------------------

    rule_key = str(
        rule
    ).strip().upper()

    descriptions = {

        "BR001": (
            "Invoice value exceeds ₹50,000 and the "
            "required E-Way Bill is missing."
        ),

        "BR002": (
            "Manual transaction was recorded without "
            "the required supervisor signoff."
        ),

        "BR003": (
            "Potential duplicate transaction identified "
            "within the defined duplicate-detection window."
        ),

        "BR004": (
            "Transaction quantity differs from warehouse "
            "stock quantity by more than the defined 5% "
            "variance threshold."
        ),

        "BR005": (
            "Weekend transaction was identified without "
            "the required business justification."
        ),

        "BR006": (
            "Entered GST amount does not match the "
            "expected GST calculation."
        ),

        "BR007": (
            "Vendor, GSTIN, state-code or GST filing-status "
            "verification condition failed."
        ),

        "BR008": (
            "ML Risk Score is at or above the defined "
            "HIGH-risk threshold of 80."
        ),

        "BR010": (
            "Discount exceeds the defined threshold and "
            "the required CFO approval was not obtained."
        ),

        "BR013": (
            "TDS is applicable and required, but the "
            "required deduction was not recorded."
        ),

        "BR014": (
            "Payment for an eligible Micro/Small MSME vendor "
            "exceeds the applicable payment-time condition."
        ),

        "BR015": (
            "ITC claimed does not match the amount reflected "
            "in GSTR-2B."
        ),

        "BR016": (
            "HSN validation status is not recorded as valid."
        ),

        "BR017": (
            "Tax-type validation condition failed for "
            "the transaction."
        ),
    }

    if rule_key in descriptions:

        return descriptions[
            rule_key
        ]

    # ------------------------------------------------------------
    # Final fallback.
    # ------------------------------------------------------------

    significance = get_value(
        finding,
        [
            "Significance",
            "Audit_Significance",
        ],
        None,
    )

    if significance is not None:

        normalized = (
            str(significance)
            .strip()
            .lower()
        )

        if normalized not in generic_descriptions:

            return format_currency_text(
                significance
            )

    return (
        "Automated control exception identified."
    )


# ================================================================
# CONTRIBUTION %
# ================================================================

def calculate_contribution(
    affected_transactions,
    total_rule_violations,
):
    """
    Contribution % =
        affected transactions /
        total individual rule-failure instances
        × 100

    This is intentionally not a unique-transaction percentage.
    A transaction may violate more than one rule.
    """

    affected = safe_float(
        affected_transactions,
        0,
    )

    total = safe_float(
        total_rule_violations,
        0,
    )

    if total <= 0:
        return None

    return round(
        (
            affected / total
        ) * 100,
        2,
    )



# ================================================================
# ROBUST REPORT VALUE LOOKUP
# ================================================================

def _normalize_key(key):
    """Normalize dictionary keys for flexible metric lookup."""
    return "".join(
        ch.lower()
        for ch in str(key)
        if ch.isalnum()
    )


def get_report_value(metadata, risk_data, keys, default=None):
    """
    Read a report value from the current audit metadata/risk output.

    The report may receive values either as flat keys or inside
    nested dictionaries such as summary, risk_summary, metrics,
    audit_data, etc. This helper keeps the report template tolerant
    of those harmless structural differences without hardcoding
    dataset-specific numbers.
    """

    if isinstance(keys, str):
        keys = [keys]

    wanted = {
        _normalize_key(key)
        for key in keys
    }

    sources = [metadata, risk_data]

    # First: exact/normalized matches at the current dictionary level.
    for source in sources:
        if isinstance(source, dict):
            for key, value in source.items():
                if _normalize_key(key) in wanted:
                    if value is not None and value != "":
                        return value

    # Second: search nested dictionaries/lists.
    visited = set()

    def walk(obj, depth=0):
        if depth > 5:
            return None

        if isinstance(obj, dict):
            obj_id = id(obj)
            if obj_id in visited:
                return None
            visited.add(obj_id)

            # Check this dictionary before going deeper.
            for key, value in obj.items():
                if _normalize_key(key) in wanted:
                    if value is not None and value != "":
                        return value

            for value in obj.values():
                result = walk(value, depth + 1)
                if result is not None:
                    return result

        elif isinstance(obj, (list, tuple)):
            for item in obj:
                result = walk(item, depth + 1)
                if result is not None:
                    return result

        return None

    for source in sources:
        result = walk(source)
        if result is not None:
            return result

    return default



# ================================================================
# PROFESSIONAL REPORT FORMATTING
# ================================================================

def _professional_shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tcPr.append(shd)
    shd.set(qn("w:fill"), fill)


def _professional_margins(cell, top=70, start=90, bottom=70, end=90):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in("w:tcMar")
    if tcMar is None:
        tcMar = OxmlElement("w:tcMar")
        tcPr.append(tcMar)

    for side, value in (
        ("top", top), ("start", start),
        ("bottom", bottom), ("end", end)
    ):
        node = tcMar.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
            tcMar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def _professional_borders(cell):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcPr.append(borders)

    for edge in ("top", "bottom", "left", "right"):
        node = borders.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            borders.append(node)
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), "5")
        node.set(qn("w:color"), "D9D9D9")


def _professional_repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    if trPr.find(qn("w:tblHeader")) is None:
        node = OxmlElement("w:tblHeader")
        node.set(qn("w:val"), "true")
        trPr.append(node)


def _professional_no_split(row):
    trPr = row._tr.get_or_add_trPr()
    if trPr.find(qn("w:cantSplit")) is None:
        trPr.append(OxmlElement("w:cantSplit"))


def _professional_keep_next(paragraph):
    pPr = paragraph._p.get_or_add_pPr()
    if pPr.find(qn("w:keepNext")) is None:
        pPr.append(OxmlElement("w:keepNext"))



def _professional_insert_section_break_before(document, table, landscape=False):
    """
    Insert a real Word section break immediately before a table.

    This is used only for wide tables so they can use the full page width.
    """

    previous = table._element.getprevious()

    # If there is no paragraph immediately before the table, create one.
    if previous is None or previous.tag != qn("w:p"):
        paragraph = OxmlElement("w:p")
        table._element.addprevious(paragraph)
    else:
        paragraph = previous

    pPr = paragraph.find(qn("w:pPr"))
    if pPr is None:
        pPr = OxmlElement("w:pPr")
        paragraph.insert(0, pPr)

    # Remove an existing section property from this paragraph.
    existing = pPr.find(qn("w:sectPr"))
    if existing is not None:
        pPr.remove(existing)

    sectPr = OxmlElement("w:sectPr")

    pgSz = OxmlElement("w:pgSz")
    pgMar = OxmlElement("w:pgMar")

    if landscape:
        pgSz.set(qn("w:w"), "15840")
        pgSz.set(qn("w:h"), "12240")
        pgSz.set(qn("w:orient"), "landscape")

        pgMar.set(qn("w:top"), "720")
        pgMar.set(qn("w:bottom"), "720")
        pgMar.set(qn("w:left"), "720")
        pgMar.set(qn("w:right"), "720")
    else:
        pgSz.set(qn("w:w"), "12240")
        pgSz.set(qn("w:h"), "15840")
        pgSz.set(qn("w:orient"), "portrait")

        pgMar.set(qn("w:top"), "893")
        pgMar.set(qn("w:bottom"), "893")
        pgMar.set(qn("w:left"), "979")
        pgMar.set(qn("w:right"), "979")

    sectPr.append(pgSz)
    sectPr.append(pgMar)

    # Preserve header/footer references from the document's main section.
    body_sect = document.sections[-1]._sectPr
    for tag in ("headerReference", "footerReference"):
        ref = body_sect.find(qn(f"w:{tag}"))
        if ref is not None:
            sectPr.append(deepcopy(ref))

    pPr.append(sectPr)


def _professional_insert_section_break_after(document, table, landscape=False):
    """
    Insert a section break immediately after a table, returning to portrait
    or applying the requested orientation.
    """

    next_element = table._element.getnext()

    if next_element is None or next_element.tag != qn("w:p"):
        paragraph = OxmlElement("w:p")
        table._element.addnext(paragraph)
    else:
        paragraph = next_element

    pPr = paragraph.find(qn("w:pPr"))
    if pPr is None:
        pPr = OxmlElement("w:pPr")
        paragraph.insert(0, pPr)

    existing = pPr.find(qn("w:sectPr"))
    if existing is not None:
        pPr.remove(existing)

    sectPr = OxmlElement("w:sectPr")
    pgSz = OxmlElement("w:pgSz")
    pgMar = OxmlElement("w:pgMar")

    if landscape:
        pgSz.set(qn("w:w"), "15840")
        pgSz.set(qn("w:h"), "12240")
        pgSz.set(qn("w:orient"), "landscape")
        pgMar.set(qn("w:top"), "720")
        pgMar.set(qn("w:bottom"), "720")
        pgMar.set(qn("w:left"), "720")
        pgMar.set(qn("w:right"), "720")
    else:
        pgSz.set(qn("w:w"), "12240")
        pgSz.set(qn("w:h"), "15840")
        pgSz.set(qn("w:orient"), "portrait")
        pgMar.set(qn("w:top"), "893")
        pgMar.set(qn("w:bottom"), "893")
        pgMar.set(qn("w:left"), "979")
        pgMar.set(qn("w:right"), "979")

    sectPr.append(pgSz)
    sectPr.append(pgMar)

    body_sect = document.sections[-1]._sectPr
    for tag in ("headerReference", "footerReference"):
        ref = body_sect.find(qn(f"w:{tag}"))
        if ref is not None:
            sectPr.append(deepcopy(ref))

    pPr.append(sectPr)




def add_landscape_section(document):
    section = document.add_section(WD_SECTION.NEW_PAGE)
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width, section.page_height = section.page_height, section.page_width
    section.top_margin = Inches(0.55)
    section.bottom_margin = Inches(0.55)
    section.left_margin = Inches(0.55)
    section.right_margin = Inches(0.55)
    section.header_distance = Inches(0.22)
    section.footer_distance = Inches(0.22)
    return section


def add_portrait_section(document):
    section = document.add_section(WD_SECTION.NEW_PAGE)
    section.orientation = WD_ORIENT.PORTRAIT
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(0.62)
    section.bottom_margin = Inches(0.62)
    section.left_margin = Inches(0.68)
    section.right_margin = Inches(0.68)
    section.header_distance = Inches(0.25)
    section.footer_distance = Inches(0.25)
    return section


def professionalize_document(document):
    """
    Final visual pass for a professional internal-audit report.

    Presentation only: no audit values, calculations, findings,
    risk scores, or validation results are changed.
    """

    NAVY = "17365D"
    BLUE = "2F75B5"
    LIGHT_BLUE = "D9EAF7"
    VERY_LIGHT_BLUE = "EEF5FB"
    GRAY = "666666"
    DARK = "222222"
    WHITE = "FFFFFF"

    # Page layout
    for section in document.sections:
        # Landscape sections get slightly smaller margins so wide audit
        # registers use the page width instead of forcing narrow columns.
        is_landscape = (
            section.orientation == WD_ORIENT.LANDSCAPE
        )

        if is_landscape:
            section.top_margin = Inches(0.52)
            section.bottom_margin = Inches(0.52)
            section.left_margin = Inches(0.52)
            section.right_margin = Inches(0.52)
            section.header_distance = Inches(0.20)
            section.footer_distance = Inches(0.20)
        else:
            section.top_margin = Inches(0.62)
            section.bottom_margin = Inches(0.62)
            section.left_margin = Inches(0.68)
            section.right_margin = Inches(0.68)
            section.header_distance = Inches(0.25)
            section.footer_distance = Inches(0.25)

    # Global typography
    styles = document.styles
    normal = styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(10)
    normal.font.color.rgb = RGBColor.from_string(DARK)
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.08

    for name, size, color, before, after in [
        ("Heading 1", 16, NAVY, 13, 7),
        ("Heading 2", 12.5, BLUE, 9, 5),
        ("Heading 3", 10.5, NAVY, 7, 4),
    ]:
        style = styles[name]
        style.font.name = "Aptos Display"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    # Paragraph hierarchy
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()

        if not text:
            continue

        if re.match(r"^\d+\.\s", text):
            paragraph.style = styles["Heading 1"]
            _professional_keep_next(paragraph)

        elif re.match(r"^\d+\.\d+\s", text):
            paragraph.style = styles["Heading 2"]
            _professional_keep_next(paragraph)

        elif re.match(r"^\d+\.\d+\.\s", text):
            paragraph.style = styles["Heading 3"]
            _professional_keep_next(paragraph)

        elif text in {
            "Key Audit Metrics",
            "Reference Model Population",
            "Audit Period",
            "Automated Risk Identification vs. Human Audit Judgment",
            "Risk Distribution",
            "Report Validation Status",
            "11.1 Rule Catalogue & Automated Test Criteria",
            "11.2 Validation Results",
            "11.3 Human Review & Approval",
        }:
            paragraph.style = styles["Heading 2"]
            _professional_keep_next(paragraph)

        else:
            paragraph.paragraph_format.space_before = Pt(0)
            paragraph.paragraph_format.space_after = Pt(5)
            paragraph.paragraph_format.line_spacing = 1.08

            for run in paragraph.runs:
                run.font.name = "Aptos"
                run.font.size = Pt(10)
                run.font.color.rgb = RGBColor.from_string(DARK)

    # Cover page
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()

        if text == "INTERNAL AUDIT ANALYTICS REPORT":
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                run.font.name = "Aptos Display"
                run.font.size = Pt(25)
                run.bold = True
                run.font.color.rgb = RGBColor.from_string(NAVY)

        elif text == "Retail Transaction Risk & Compliance":
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                run.font.name = "Aptos Display"
                run.font.size = Pt(15)
                run.bold = True
                run.font.color.rgb = RGBColor.from_string(BLUE)

        elif text == (
            "AI-Enabled Continuous Auditing and Machine Learning Risk Assessment"
        ):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                run.font.name = "Aptos"
                run.font.size = Pt(10.5)
                run.font.color.rgb = RGBColor.from_string(GRAY)

    # Tables
    for table in document.tables:
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True

        if table.rows:
            _professional_repeat_header(table.rows[0])

        for row_index, row in enumerate(table.rows):
            _professional_no_split(row)

            for cell in row.cells:
                cell.vertical_alignment = (
                    WD_CELL_VERTICAL_ALIGNMENT.CENTER
                )
                _professional_margins(cell)
                _professional_borders(cell)

                if row_index == 0:
                    _professional_shade(cell, NAVY)
                elif row_index % 2 == 0:
                    _professional_shade(cell, VERY_LIGHT_BLUE)

                for paragraph in cell.paragraphs:
                    paragraph.paragraph_format.space_before = Pt(0)
                    paragraph.paragraph_format.space_after = Pt(2)
                    paragraph.paragraph_format.line_spacing = 1.0

                    for run in paragraph.runs:
                        run.font.name = "Aptos"
                        run.font.size = Pt(
                            8.8 if len(table.columns) >= 7 else (
                                8.8 if len(table.columns) >= 5 else 9
                            )
                        )

                        if row_index == 0:
                            run.bold = True
                            run.font.color.rgb = (
                                RGBColor.from_string(WHITE)
                            )
                        else:
                            run.font.color.rgb = (
                                RGBColor.from_string(DARK)
                            )

    # First table = cover metadata
    if document.tables:
        cover_table = document.tables[0]

        for row in cover_table.rows[1:]:
            if len(row.cells) >= 2:
                _professional_shade(
                    row.cells[0],
                    LIGHT_BLUE,
                )

                for run in row.cells[0].paragraphs[0].runs:
                    run.bold = True
                    run.font.color.rgb = (
                        RGBColor.from_string(NAVY)
                    )

    # Header/footer
    for section in document.sections:
        header_paragraph = section.header.paragraphs[0]
        header_paragraph.text = (
            "RETAIL AUDIT ANALYTICS  |  INTERNAL"
        )
        header_paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT

        for run in header_paragraph.runs:
            run.font.name = "Aptos"
            run.font.size = Pt(7.5)
            run.bold = True
            run.font.color.rgb = RGBColor.from_string(GRAY)

        footer_paragraph = section.footer.paragraphs[0]
        footer_paragraph.clear()
        footer_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

        run = footer_paragraph.add_run(
            "CONFIDENTIAL — INTERNAL AUDIT USE  |  Page "
        )
        run.font.name = "Aptos"
        run.font.size = Pt(7.5)
        run.font.color.rgb = RGBColor.from_string(GRAY)

        fld_begin = OxmlElement("w:fldChar")
        fld_begin.set(qn("w:fldCharType"), "begin")

        instr = OxmlElement("w:instrText")
        instr.set(qn("xml:space"), "preserve")
        instr.text = "PAGE"

        fld_end = OxmlElement("w:fldChar")
        fld_end.set(qn("w:fldCharType"), "end")

        run._r.append(fld_begin)
        run._r.append(instr)
        run._r.append(fld_end)

    # Remove excessive blank paragraphs only.
    blank_count = 0

    for paragraph in list(document.paragraphs):
        if not paragraph.text.strip():
            blank_count += 1
            if blank_count > 2:
                parent = paragraph._element.getparent()
                if parent is not None:
                    parent.remove(paragraph._element)
        else:
            blank_count = 0


    return document


# ================================================================
# CREATE REPORT
# ================================================================

def create_report(
    output_path,
    metadata,
    risk_data,
    findings,
    management_actions,
    narrative,
    validation,
):
    """
    Generate the final Internal Audit Analytics Report.

    IMPORTANT:
    All current audit values come from the current metadata,
    risk analysis and findings. No old reference-test audit
    results are hardcoded into the report.
    """

    metadata = metadata or {}
    risk_data = risk_data or {}
    narrative = narrative or {}
    validation = validation or {}

    findings = normalize_findings(
        findings
    )

    management_actions = normalize_actions(
        management_actions
    )

    # ============================================================
    # CURRENT AUDIT POPULATION
    # ============================================================
    #
    # Read current values from the actual audit result first.
    # These aliases also support nested summary/risk dictionaries.
    # No dataset-specific result values are hardcoded here.
    # ============================================================

    current_population = safe_int(
        get_report_value(
            metadata,
            risk_data,
            [
                "report_population",
                "current_audit_population",
                "current_population",
                "audit_population",
                "total_transactions",
                "Total_Transactions",
                "Current Audit Population",
            ],
            0,
        )
    )

    ca_fail = safe_int(
        get_report_value(
            metadata,
            risk_data,
            [
                "ca_fail",
                "ca_fail_transactions",
                "CA_FAIL",
                "CA_FAIL_Transactions",
                "CA Fail Transactions",
            ],
            0,
        )
    )

    ca_pass = safe_int(
        get_report_value(
            metadata,
            risk_data,
            [
                "ca_pass",
                "ca_pass_transactions",
                "CA_PASS",
                "CA_PASS_Transactions",
                "CA Pass Transactions",
            ],
            0,
        )
    )

    integrated_high = safe_int(
        get_report_value(
            metadata,
            risk_data,
            [
                "integrated_high",
                "integrated_high_risk",
                "Integrated_HIGH",
                "Integrated_High",
                "Integrated HIGH",
            ],
            0,
        )
    )

    integrated_low = safe_int(
        get_report_value(
            metadata,
            risk_data,
            [
                "integrated_low",
                "integrated_low_risk",
                "Integrated_LOW",
                "Integrated_Low",
                "Integrated LOW",
            ],
            0,
        )
    )

    ml_high = safe_int(
        get_report_value(
            metadata,
            risk_data,
            [
                "ml_high",
                "ml_high_risk",
                "ML_HIGH",
                "ML_High",
                "ML HIGH",
            ],
            0,
        )
    )

    ml_normal = safe_int(
        get_report_value(
            metadata,
            risk_data,
            [
                "ml_normal",
                "ml_normal_risk",
                "ML_NORMAL",
                "ML_Normal",
                "ML Normal",
            ],
            0,
        )
    )

    average_score = get_report_value(
        metadata,
        risk_data,
        [
            "average_ml_risk_score",
            "average_risk_score",
            "avg_ml_risk_score",
            "Average_ML_Risk_Score",
            "Average ML Risk Score",
        ],
        None,
    )

    rule_violations = safe_int(
        get_report_value(
            metadata,
            risk_data,
            [
                "rule_violations",
                "rule_failure_instances",
                "total_rule_violations",
                "CA_Rule_Failure_Instances",
                "Rule_Failure_Instances",
                "Individual CA Rule-Failure Instances",
            ],
            0,
        )
    )

    active_findings = safe_int(
        get_report_value(
            metadata,
            risk_data,
            [
                "active_findings",
                "finding_count",
                "findings_count",
                "Active_Audit_Findings",
                "Active Findings",
            ],
            len(findings),
        )
    )

    management_action_count = safe_int(
        get_report_value(
            metadata,
            risk_data,
            [
                "management_actions",
                "management_action_count",
                "management_actions_count",
                "Management_Action_Recommendations",
                "Management Action Recommendations",
            ],
            len(management_actions),
        )
    )

    source_file = get_report_value(
        metadata,
        risk_data,
        [
            "source_file",
            "dataset_name",
            "filename",
            "file_name",
            "Source Dataset",
        ],
        "Uploaded dataset",
    )

    # ============================================================
    # REFERENCE MODEL INFORMATION
    # ============================================================

    reference_training = get_report_value(
        metadata,
        risk_data,
        [
            "reference_training_population",
            "reference_model_population",
            "Reference_Training_Population",
            "Reference Model Population",
        ],
        None,
    )

    reference_development = get_report_value(
        metadata,
        risk_data,
        [
            "reference_development_population",
            "reference_model_development_population",
            "Reference_Development_Population",
            "Reference Development Population",
        ],
        None,
    )

    reference_test = get_report_value(
        metadata,
        risk_data,
        [
            "reference_test_population",
            "reference_model_test_population",
            "Reference_Test_Population",
            "Reference Test Population",
        ],
        None,
    )

    model_name = get_report_value(
        metadata,
        risk_data,
        [
            "model_name",
            "reference_model",
            "ml_model",
            "Reference ML Model",
            "Reference Model",
        ],
        "Isolation Forest",
    )

    risk_score_scale = get_report_value(
        metadata,
        risk_data,
        [
            "risk_score_scale",
            "Risk Score Scale",
        ],
        "0-100 percentile-based analytical score",
    )

    ml_threshold = safe_int(
        get_report_value(
            metadata,
            risk_data,
            [
                "ml_high_threshold",
                "risk_score_threshold",
                "high_risk_threshold",
                "ML_HIGH_Threshold",
                "ML HIGH Threshold",
            ],
            80,
        )
    )

    # ============================================================
    # DOCUMENT
    # ============================================================

    document = Document()

    set_document_defaults(
        document
    )

    # ============================================================
    # COVER PAGE
    # ============================================================

    title = document.add_paragraph()

    title.alignment = (
        WD_ALIGN_PARAGRAPH.CENTER
    )

    run = title.add_run(
        "INTERNAL AUDIT ANALYTICS REPORT"
    )

    run.bold = True
    run.font.size = Pt(22)

    subtitle = document.add_paragraph()

    subtitle.alignment = (
        WD_ALIGN_PARAGRAPH.CENTER
    )

    run = subtitle.add_run(
        "Retail Transaction Risk & Compliance"
    )

    run.bold = True
    run.font.size = Pt(15)

    subtitle2 = document.add_paragraph()

    subtitle2.alignment = (
        WD_ALIGN_PARAGRAPH.CENTER
    )

    run = subtitle2.add_run(
        "AI-Enabled Continuous Auditing and "
        "Machine Learning Risk Assessment"
    )

    run.font.size = Pt(11)

    document.add_paragraph()

    cover_rows = [

        (
            "Report Type",
            (
                "Internal Audit Analytics / "
                "Continuous Auditing Support"
            ),
        ),

        (
            "Audit Area",
            "Retail Transaction Risk & Compliance",
        ),

        (
            "Current Audit Population",
            (
                f"{current_population:,} "
                f"transactions"
            ),
        ),

        (
            "Source Dataset",
            str(source_file),
        ),

        (
            "Reference ML Model",
            str(model_name),
        ),

        (
            "Report Status",
            "Current Uploaded Dataset Audit",
        ),

        (
            "Quality Control Status",
            str(
                metadata.get(
                    "qc_status",
                    "PASSED",
                )
            ),
        ),
    ]

    add_two_column_table(
        document,
        cover_rows,
    )

    document.add_page_break()

    # ============================================================
    # 1. EXECUTIVE SUMMARY
    # ============================================================

    add_heading(
        document,
        "1. Executive Summary",
        1,
    )

    ca_fail_pct = (
        (
            ca_fail
            / current_population
        )
        * 100
        if current_population
        else 0
    )

    ca_pass_pct = (
        (
            ca_pass
            / current_population
        )
        * 100
        if current_population
        else 0
    )

    executive_text = (
        f"This internal audit analytics report presents "
        f"the automated results for the current uploaded "
        f"audit population of {current_population:,} "
        f"transactions sourced from {source_file}. "
        f"The continuous auditing analysis identified "
        f"{ca_fail:,} CA FAIL transactions "
        f"({format_percentage(ca_fail_pct)}) "
        f"and {ca_pass:,} CA PASS transactions "
        f"({format_percentage(ca_pass_pct)}). "
        f"Machine learning risk scoring categorized "
        f"{ml_high:,} transactions as ML HIGH and "
        f"{ml_normal:,} as ML NORMAL."
    )

    add_body(
        document,
        executive_text,
    )

    integrated_text = (
        f"The integrated risk assessment classified "
        f"{integrated_high:,} transactions as Integrated "
        f"HIGH and {integrated_low:,} as Integrated LOW. "
        f"The analysis recorded {rule_violations:,} "
        f"individual rule-failure instances across "
        f"{active_findings} active findings. "
        f"{management_action_count} corresponding "
        f"management action recommendations were prepared. "
        f"The generated-report validation status was "
        f"{validation.get('status', 'NOT AVAILABLE')}."
    )

    add_body(
        document,
        integrated_text,
    )

    # ============================================================
    # KEY METRICS
    # ============================================================

    add_heading(
        document,
        "Key Audit Metrics",
        2,
    )

    table = document.add_table(
        rows=1,
        cols=2,
    )

    set_cell_text(
        table.rows[0].cells[0],
        "Audit Metric",
        bold=True,
    )

    set_cell_text(
        table.rows[0].cells[1],
        "Value",
        bold=True,
    )

    metrics = [

        (
            "Current Audit Population",
            format_number(
                current_population
            ),
        ),

        (
            "CA FAIL Transactions",
            format_number(
                ca_fail
            ),
        ),

        (
            "CA PASS Transactions",
            format_number(
                ca_pass
            ),
        ),

        (
            "Integrated HIGH-Risk Classification",
            format_number(
                integrated_high
            ),
        ),

        (
            "Integrated LOW-Risk Classification",
            format_number(
                integrated_low
            ),
        ),

        (
            "ML HIGH-Risk Classification",
            format_number(
                ml_high
            ),
        ),

        (
            "ML Normal-Risk Classification",
            format_number(
                ml_normal
            ),
        ),

        (
            "Individual CA Rule-Failure Instances",
            format_number(
                rule_violations
            ),
        ),

        (
            "Average ML Risk Score",
            (
                f"{safe_float(average_score):.2f}"
                if average_score is not None
                else "N/A"
            ),
        ),

        (
            "Active Audit Findings",
            format_number(
                active_findings
            ),
        ),

        (
            "Management Action Recommendations",
            format_number(
                management_action_count
            ),
        ),
    ]

    for key, value in metrics:

        cells = table.add_row().cells

        set_cell_text(
            cells[0],
            key,
        )

        set_cell_text(
            cells[1],
            value,
        )

    style_table(
        table,
        widths=[
            4.8,
            2.5,
        ],
    )

    # ============================================================
    # 2. AUDIT SCOPE & BASIS
    # ============================================================

    add_heading(
        document,
        "2. Audit Scope & Basis",
        1,
    )

    add_body(
        document,
        (
            f"The audit scope is restricted to the current "
            f"uploaded audit population of {current_population:,} "
            f"transactions contained in {source_file}. "
            "The frozen reference machine-learning model "
            "was applied without retraining on the uploaded "
            "dataset."
        ),
    )

    add_body(
        document,
        (
            "The current uploaded audit population is "
            "reported separately from the populations used "
            "to develop and evaluate the frozen reference "
            "model. A newly uploaded dataset is not treated "
            "as the original reference-model held-out test "
            "population."
        ),
    )

    add_heading(
        document,
        "Reference Model Population",
        2,
    )

    reference_rows = [

        (
            "Reference Model Population",
            (
                format_number(
                    reference_training
                )
                if reference_training is not None
                else "Not available"
            ),
        ),

        (
            "Reference Development Population",
            (
                format_number(
                    reference_development
                )
                if reference_development is not None
                else "Not available"
            ),
        ),

        (
            "Reference Test Population",
            (
                format_number(
                    reference_test
                )
                if reference_test is not None
                else "Not available"
            ),
        ),
    ]

    add_two_column_table(
        document,
        reference_rows,
    )

    # ============================================================
    # 3. AUDIT APPROACH & PROCEDURES
    # ============================================================

    add_heading(
        document,
        "3. Audit Approach & Procedures Performed",
        1,
    )

    procedures = [

        (
            "Prepared and validated the transaction data "
            "supplied in the current uploaded dataset."
        ),

        (
            "Validated the uploaded dataset against the "
            "required retail transaction schema and "
            "feature definitions."
        ),

        (
            "Applied the frozen reference machine-learning "
            "model without retraining it on the uploaded "
            "dataset."
        ),

        (
            "Applied deterministic continuous-auditing rules "
            "to the current audit population."
        ),

        (
            "Converted machine-learning anomaly severity "
            "into the validated 0–100 percentile-based "
            "Risk_Score."
        ),

        (
            f"Applied the validated ML risk threshold of "
            f"Risk_Score >= {ml_threshold} for ML HIGH "
            "classification."
        ),

        (
            "Integrated ML risk indicators with continuous-"
            "auditing rule exceptions to produce the final "
            "integrated risk status."
        ),

        (
            "Consolidated rule-level exceptions into the "
            "audit finding register and generated recommended "
            "corrective actions."
        ),

        (
            "Performed deterministic reconciliation of "
            "population counts, risk classifications, "
            "findings, management actions and report metrics."
        ),

        (
            "Generated the audit narrative through the "
            "Agentic AI reporting layer and validated the "
            "report against the source audit results."
        ),
    ]

    for procedure in procedures:

        add_bullet(
            document,
            procedure,
        )

    add_heading(
        document,
        "Audit Period",
        2,
    )

    add_body(
        document,
        (
            "Not specified in the supplied transaction "
            "dataset. The report therefore does not assign "
            "an accounting or financial year that is not "
            "supported by source data."
        ),
    )

    # ============================================================
    # 4. OVERALL RISK ASSESSMENT
    # ============================================================

    add_heading(
        document,
        "4. Overall Risk Assessment",
        1,
    )

    add_two_column_table(
        document,
        [

            (
                "Overall Assessment",
                (
                    "Automated exceptions identified; "
                    "management review required"
                ),
            ),

            (
                "Current Audit Population",
                format_number(
                    current_population
                ),
            ),

            (
                "Integrated HIGH",
                format_number(
                    integrated_high
                ),
            ),

            (
                "Integrated LOW",
                format_number(
                    integrated_low
                ),
            ),

            (
                "CA FAIL",
                format_number(
                    ca_fail
                ),
            ),

            (
                "CA PASS",
                format_number(
                    ca_pass
                ),
            ),

            (
                "ML HIGH",
                format_number(
                    ml_high
                ),
            ),

            (
                "ML Normal",
                format_number(
                    ml_normal
                ),
            ),

            (
                "Average ML Risk Score",
                (
                    f"{safe_float(average_score):.2f}"
                    if average_score is not None
                    else "N/A"
                ),
            ),
        ],
    )

    add_heading(
        document,
        "Automated Risk Identification vs. Human Audit Judgment",
        2,
    )

    add_body(
        document,
        (
            "Automated Risk Identification: deterministic "
            "continuous-auditing rules and machine-learning "
            "analytics identify potential control exceptions "
            "and statistical anomalies."
        ),
    )

    add_body(
        document,
        (
            "Human Audit Judgment: final determination requires "
            "human review, contextual verification, supporting "
            "evidence and management assessment."
        ),
    )

    # ============================================================
    # RISK DISTRIBUTION
    # ============================================================

    add_heading(
        document,
        "Risk Distribution",
        2,
    )

    risk_table = document.add_table(
        rows=1,
        cols=3,
    )

    for index, header in enumerate(
        [
            "Final Risk Classification",
            "Transaction Count",
            "Percentage",
        ]
    ):

        set_cell_text(
            risk_table.rows[0].cells[index],
            header,
            bold=True,
        )

    for label, count in [

        (
            "HIGH",
            integrated_high,
        ),

        (
            "LOW",
            integrated_low,
        ),
    ]:

        cells = risk_table.add_row().cells

        percentage = (
            (
                count
                / current_population
            )
            * 100
            if current_population
            else 0
        )

        set_cell_text(
            cells[0],
            label,
        )

        set_cell_text(
            cells[1],
            format_number(
                count
            ),
        )

        set_cell_text(
            cells[2],
            format_percentage(
                percentage
            ),
        )

    total_cells = (
        risk_table.add_row().cells
    )

    set_cell_text(
        total_cells[0],
        "TOTAL",
        bold=True,
    )

    set_cell_text(
        total_cells[1],
        format_number(
            integrated_high
            + integrated_low
        ),
        bold=True,
    )

    set_cell_text(
        total_cells[2],
        "100.00%",
        bold=True,
    )

    style_table(
        risk_table,
        widths=[
            3.2,
            2.0,
            1.5,
        ],
    )

    # ============================================================
    # 5. KEY AUDIT FINDINGS
    # ============================================================

    add_heading(
        document,
        "5. Key Audit Findings",
        1,
    )

    add_body(
        document,
        (
            f"The continuous audit procedures identified "
            f"{active_findings} active findings across the "
            f"{current_population:,}-transaction current "
            "audit population. These findings represent "
            "automated control exceptions requiring human "
            "verification."
        ),
    )

    # ============================================================
    # 5.1 FINDINGS OVERVIEW
    # ============================================================

    add_heading(
        document,
        "5.1 Findings Overview",
        2,
    )

    findings_table = document.add_table(
        rows=1,
        cols=5,
    )

    headers = [

        "Finding",

        "Rule",

        "Affected",

        "Affected %",

        "Finding Description",
    ]

    for index, header in enumerate(
        headers
    ):

        set_cell_text(
            findings_table.rows[0].cells[index],
            header,
            bold=True,
            size=8,
        )

    for index, finding in enumerate(
        findings,
        start=1,
    ):

        finding_id = get_value(
            finding,
            [
                "Finding_ID",
                "Finding ID",
                "finding_id",
                "FindingID",
            ],
            f"F-{index:03d}",
        )

        rule = get_value(
            finding,
            [
                "Rule",
                "Rule_ID",
                "Rule ID",
                "rule",
            ],
            "",
        )

        affected = safe_int(
            get_value(
                finding,
                [
                    "Affected_Transactions",
                    "Affected Transactions",
                    "Affected_Txns",
                    "Affected Txns",
                ],
                0,
            )
        )

        affected_percentage = get_value(
            finding,
            [
                "Affected_Percentage",
                "Affected Percentage",
                "Affected %",
            ],
            None,
        )

        if affected_percentage is None:

            affected_percentage = (
                (
                    affected
                    / current_population
                )
                * 100
                if current_population
                else 0
            )

        # ========================================================
        # FIX:
        # Use meaningful rule-specific description.
        # ========================================================

        description = get_finding_description(
            finding,
            rule,
        )

        cells = (
            findings_table.add_row().cells
        )

        set_cell_text(
            cells[0],
            finding_id,
            size=8,
        )

        set_cell_text(
            cells[1],
            rule,
            size=8,
        )

        set_cell_text(
            cells[2],
            format_number(
                affected
            ),
            size=8,
        )

        set_cell_text(
            cells[3],
            format_percentage(
                affected_percentage
            ),
            size=8,
        )

        set_cell_text(
            cells[4],
            description,
            size=8,
        )

    style_table(
        findings_table,
        widths=[
            0.75,
            0.65,
            0.8,
            0.85,
            4.05,
        ],
    )

    # ============================================================
    # 5.2 DETAILED FINDINGS
    # ============================================================

    add_heading(
        document,
        "5.2 Detailed Findings",
        2,
    )

    for index, finding in enumerate(
        findings,
        start=1,
    ):

        finding_id = get_value(
            finding,
            [
                "Finding_ID",
                "Finding ID",
                "finding_id",
            ],
            f"F-{index:03d}",
        )

        rule = get_value(
            finding,
            [
                "Rule",
                "Rule_ID",
                "Rule ID",
            ],
            "",
        )

        # Use the same meaningful description here.
        description = get_finding_description(
            finding,
            rule,
        )

        affected = safe_int(
            get_value(
                finding,
                [
                    "Affected_Transactions",
                    "Affected Transactions",
                    "Affected_Txns",
                    "Affected Txns",
                ],
                0,
            )
        )

        affected_percentage = get_value(
            finding,
            [
                "Affected_Percentage",
                "Affected Percentage",
                "Affected %",
            ],
            None,
        )

        if affected_percentage is None:

            affected_percentage = (
                (
                    affected
                    / current_population
                )
                * 100
                if current_population
                else 0
            )

        significance = get_value(
            finding,
            [
                "Significance",
                "Audit_Significance",
            ],
            "Automated analytical exception",
        )

        criteria = get_value(
            finding,
            [
                "Criteria",
                "Rule_Criteria",
                "Control_Criteria",
            ],
            (
                f"Exception condition defined by "
                f"automated rule {rule}."
            ),
        )

        risk_impact = get_value(
            finding,
            [
                "Risk_Potential_Impact",
                "Risk / Potential Impact",
                "Potential_Impact",
                "Risk_Impact",
            ],
            (
                "The exception may indicate a control "
                "weakness or documentation/compliance issue. "
                "Actual business impact must be established "
                "through human audit review."
            ),
        )

        root_cause = get_value(
            finding,
            [
                "Root_Cause_Assessment",
                "Root Cause Assessment",
                "Root_Cause",
            ],
            (
                "Not determined through automated analytics. "
                "Root cause requires management investigation "
                "and auditor validation."
            ),
        )

        add_heading(
            document,
            (
                f"{finding_id} — {rule} — "
                f"{description}"
            ),
            3,
        )

        add_body(
            document,
            "Automated Risk Classification",
            bold=True,
        )

        add_body(
            document,
            (
                f"Affected Population: "
                f"{affected:,} transactions "
                f"({format_percentage(affected_percentage)} "
                f"of the current audit population)"
            ),
        )

        add_body(
            document,
            f"Audit Significance: {significance}",
        )

        add_body(
            document,
            f"Criteria: {criteria}",
        )

        add_body(
            document,
            (
                f"Risk / Potential Impact: "
                f"{risk_impact}"
            ),
        )

        add_body(
            document,
            (
                f"Root Cause Assessment: "
                f"{root_cause}"
            ),
        )

    # The audit-review note is intentionally kept out of this point in the
    # document flow. It previously landed on a nearly empty page when the
    # detailed findings filled the preceding page. The same limitation and
    # human-review requirement are already stated in the detailed findings,
    # risk analysis and conclusion sections.

    # ============================================================
    # 5.3 DETAILED FINDING REGISTER
    # ============================================================

    add_landscape_section(document)

    add_heading(
        document,
        "5.3 Detailed Finding Register",
        2,
    )

    register = document.add_table(
        rows=1,
        cols=7,
    )

    register.autofit = False

    register_headers = [

        "Finding ID",

        "Rule",

        "Finding Description",

        "Affected Txns",

        "Affected %",

        "Contribution %",

        "Significance",
    ]

    for index, header in enumerate(
        register_headers
    ):

        set_cell_text(
            register.rows[0].cells[index],
            header,
            bold=True,
            size=8,
        )

    for index, finding in enumerate(
        findings,
        start=1,
    ):

        finding_id = get_value(
            finding,
            [
                "Finding_ID",
                "Finding ID",
                "finding_id",
            ],
            f"F-{index:03d}",
        )

        rule = get_value(
            finding,
            [
                "Rule",
                "Rule_ID",
                "Rule ID",
            ],
            "",
        )

        # ========================================================
        # FIX:
        # Use rule-specific description instead of generic text.
        # ========================================================

        description = get_finding_description(
            finding,
            rule,
        )

        affected = safe_int(
            get_value(
                finding,
                [
                    "Affected_Transactions",
                    "Affected Transactions",
                    "Affected_Txns",
                    "Affected Txns",
                ],
                0,
            )
        )

        affected_percentage = get_value(
            finding,
            [
                "Affected_Percentage",
                "Affected Percentage",
                "Affected %",
            ],
            None,
        )

        if affected_percentage is None:

            affected_percentage = (
                (
                    affected
                    / current_population
                )
                * 100
                if current_population
                else 0
            )

        contribution = calculate_contribution(
            affected,
            rule_violations,
        )

        significance = get_value(
            finding,
            [
                "Significance",
                "Audit_Significance",
            ],
            "Automated analytical exception",
        )

        cells = (
            register.add_row().cells
        )

        values = [

            finding_id,

            rule,

            description,

            format_number(
                affected
            ),

            format_percentage(
                affected_percentage
            ),

            (
                format_percentage(
                    contribution
                )
                if contribution is not None
                else "N/A"
            ),

            significance,
        ]

        for cell, value in zip(
            cells,
            values,
        ):

            set_cell_text(
                cell,
                value,
                size=7,
            )

    style_table(
        register,
        widths=[
            0.72, 0.68, 2.40, 0.95, 0.88, 1.02, 2.75,
        ],
    )

    add_body(
        document,
        (
            "Contribution % is calculated as affected "
            "transactions divided by total individual "
            "rule-failure instances. Because a single "
            "transaction may violate multiple rules, "
            "contribution percentages are not expected "
            "to sum to 100%."
        ),
    )

    add_portrait_section(document)

    # ============================================================
    # 6. RISK ANALYSIS
    # ============================================================

    add_heading(
        document,
        "6. Risk Analysis",
        1,
    )

    risk_text = (
        f"Risk_Score is a percentile-based metric ranging "
        f"from 0 to 100, where ML HIGH is defined as a score "
        f"of {ml_threshold} or greater. It is an analytical "
        "indicator and does not represent a probability, "
        "confidence measure, monetary value or estimate of "
        "financial loss."
    )

    add_body(
        document,
        risk_text,
    )

    if average_score is not None:

        add_body(
            document,
            (
                f"The current population exhibited an average "
                f"ML Risk Score of "
                f"{safe_float(average_score):.2f}."
            ),
        )

    add_body(
        document,
        (
            f"The analytical engine logged "
            f"{rule_violations:,} rule-failure instances. "
            "This figure measures total rule-level exception "
            "events rather than unique transactions, because "
            "an individual transaction may violate multiple "
            "rules."
        ),
    )

    add_body(
        document,
        (
            f"The {active_findings} active automated findings "
            "represent risk indicators and automated "
            "analytical control exceptions. Root cause was "
            "not determined through automated analytics and "
            "requires management investigation and auditor "
            "validation."
        ),
    )

    # ============================================================
    # 7. MANAGEMENT ACTION PLAN
    # ============================================================

    add_landscape_section(document)

    add_heading(
        document,
        "7. Recommended Corrective Action Plan",
        1,
    )

    add_body(
        document,
        (
            "The following actions are recommendations for "
            "management consideration. They represent proposed "
            "remediation steps and should not be interpreted "
            "as completed remediation or as management responses."
        ),
    )

    # Keep the section heading, explanatory note and action table on the
    # same landscape section. A second section break here created an
    # unnecessary mostly-empty page before the table.

    action_table = document.add_table(
        rows=1,
        cols=7,
    )

    action_table.autofit = False

    action_headers = [

        "Finding ID",

        "Rule",

        "Affected Txns",

        "Affected %",

        "Priority",

        "Responsible Function",

        "Recommended Corrective Action",
    ]

    for index, header in enumerate(
        action_headers
    ):

        set_cell_text(
            action_table.rows[0].cells[index],
            header,
            bold=True,
            size=8,
        )

    # ============================================================
    # FINDING LOOKUP
    # ============================================================

    finding_lookup = {}

    for finding in findings:

        finding_id = get_value(
            finding,
            [
                "Finding_ID",
                "Finding ID",
                "finding_id",
            ],
            "",
        )

        if finding_id:

            finding_lookup[
                str(finding_id)
            ] = finding

    # ============================================================
    # FALLBACK MANAGEMENT ACTIONS
    # ============================================================

    if not management_actions:

        for index, finding in enumerate(
            findings,
            start=1,
        ):

            finding_id = get_value(
                finding,
                [
                    "Finding_ID",
                    "Finding ID",
                    "finding_id",
                ],
                f"F-{index:03d}",
            )

            rule = get_value(
                finding,
                [
                    "Rule",
                    "Rule_ID",
                    "Rule ID",
                ],
                "",
            )

            management_actions.append(
                {
                    "Finding_ID": finding_id,

                    "Rule": rule,

                    "Affected_Transactions": (
                        get_value(
                            finding,
                            [
                                "Affected_Transactions",
                                "Affected Transactions",
                                "Affected_Txns",
                                "Affected Txns",
                            ],
                            0,
                        )
                    ),

                    "Affected_Percentage": (
                        get_value(
                            finding,
                            [
                                "Affected_Percentage",
                                "Affected Percentage",
                                "Affected %",
                            ],
                            None,
                        )
                    ),

                    "Priority": (
                        get_value(
                            finding,
                            [
                                "Priority",
                                "Risk_Priority",
                                "Risk Priority",
                            ],
                            "Management attention",
                        )
                    ),

                    "Responsible_Function": (
                        "Relevant Process Owner"
                    ),

                    "Recommended_Corrective_Action": (
                        "Investigate the identified "
                        "exception, validate supporting "
                        "evidence and implement corrective "
                        "controls where required."
                    ),
                }
            )

    # ============================================================
    # MANAGEMENT ACTION TABLE
    # ============================================================

    for action in management_actions:

        finding_id = get_value(
            action,
            [
                "Finding_ID",
                "Finding ID",
                "finding_id",
            ],
            "",
        )

        source_finding = (
            finding_lookup.get(
                str(finding_id),
                {},
            )
        )

        rule = get_value(
            action,
            [
                "Rule",
                "Rule_ID",
                "Rule ID",
            ],
            get_value(
                source_finding,
                [
                    "Rule",
                    "Rule_ID",
                    "Rule ID",
                ],
                "",
            ),
        )

        affected = get_value(
            action,
            [
                "Affected_Transactions",
                "Affected Transactions",
                "Affected_Txns",
                "Affected Txns",
            ],
            get_value(
                source_finding,
                [
                    "Affected_Transactions",
                    "Affected Transactions",
                    "Affected_Txns",
                    "Affected Txns",
                ],
                0,
            ),
        )

        affected = safe_int(
            affected,
            0,
        )

        affected_percentage = get_value(
            action,
            [
                "Affected_Percentage",
                "Affected Percentage",
                "Affected %",
            ],
            get_value(
                source_finding,
                [
                    "Affected_Percentage",
                    "Affected Percentage",
                    "Affected %",
                ],
                None,
            ),
        )

        if affected_percentage is None:

            affected_percentage = (
                (
                    affected
                    / current_population
                )
                * 100
                if current_population
                else 0
            )

        priority = get_value(
            action,
            [
                "Priority",
                "Risk_Priority",
                "Risk Priority",
            ],
            get_value(
                source_finding,
                [
                    "Priority",
                    "Risk_Priority",
                    "Risk Priority",
                ],
                "Management attention",
            ),
        )

        responsible_function = get_value(
            action,
            [
                "Responsible_Function",
                "Responsible Function",
                "responsible_function",
                "Owner",
                "owner",
            ],
            None,
        )

        if not responsible_function:

            responsible_function = (
                "Relevant Process Owner"
            )

        corrective_action = get_value(
            action,
            [
                "Recommended_Corrective_Action",
                "Recommended Corrective Action",
                "Corrective_Action",
                "Corrective Action",
                "Management_Action",
                "Management Action",
            ],
            None,
        )

        if not corrective_action:

            corrective_action = (
                "Investigate the identified exception, "
                "validate supporting evidence and implement "
                "corrective controls where required."
            )

        cells = (
            action_table.add_row().cells
        )

        values = [

            finding_id,

            rule,

            format_number(
                affected
            ),

            format_percentage(
                affected_percentage
            ),

            priority,

            responsible_function,

            corrective_action,
        ]

        for cell, value in zip(
            cells,
            values,
        ):

            set_cell_text(
                cell,
                value,
                size=7,
            )

    style_table(
        action_table,
        widths=[
            0.72, 0.68, 0.95, 0.88, 1.05, 1.45, 3.55,
        ],
    )

    # ============================================================
    # 7.1 MANAGEMENT ACCOUNTABILITY
    # ============================================================

    add_portrait_section(document)

    add_heading(
        document,
        "7.1 Management Accountability Note",
        2,
    )

    add_body(
        document,
        (
            "Responsible functions shown in the action plan "
            "identify the business area best positioned to "
            "investigate or remediate the corresponding "
            "exception. Target dates, management responses "
            "and closure status are not supplied by the "
            "automated audit dataset and therefore are not "
            "fabricated in this report."
        ),
    )

    # ============================================================
    # 8. OVERALL ASSESSMENT & CONCLUSION
    # ============================================================

    add_heading(
        document,
        "8. Overall Assessment & Conclusion",
        1,
    )

    conclusion_text = (
        f"The automated analytics performed on the "
        f"{current_population:,} transactions in the current "
        f"audit population identified "
        f"{integrated_high:,} Integrated HIGH classifications "
        f"and {rule_violations:,} individual rule-failure "
        f"instances across {active_findings} active findings. "
        "These results represent automated analytical "
        "exceptions requiring human review and evidence-based "
        "assessment."
    )

    add_body(
        document,
        conclusion_text,
    )

    add_body(
        document,
        (
            "Audit Disposition: Automated findings require "
            "management investigation and human audit "
            "verification before any final determination "
            "is made."
        ),
    )

    # ============================================================
    # 9. IMPORTANT LIMITATIONS
    # ============================================================

    add_heading(
        document,
        "9. Important Limitations",
        1,
    )

    limitation_text = (
        f"The analysis covers the {current_population:,} "
        "transactions supplied in the current uploaded "
        "dataset. The frozen reference ML model was applied "
        "without retraining on the uploaded data. "
        f"The Risk_Score is a 0–100 percentile-based "
        f"analytical score, with Risk_Score >= {ml_threshold} "
        "defining ML HIGH; it is not a probability, confidence "
        "measure, monetary amount or estimate of impact. "
        "Root cause and business impact were not determined "
        "by the automated analytics."
    )

    add_body(
        document,
        limitation_text,
    )

    reference_limitation_parts = []

    if reference_training is not None:

        reference_limitation_parts.append(
            f"The reference model training population "
            f"contained {int(reference_training):,} transactions."
        )

    if reference_development is not None:

        reference_limitation_parts.append(
            f"The reference development population contained "
            f"{int(reference_development):,} transactions."
        )

    if reference_test is not None:

        reference_limitation_parts.append(
            f"The original reference test population contained "
            f"{int(reference_test):,} transactions."
        )

    if reference_limitation_parts:

        add_body(
            document,
            " ".join(
                reference_limitation_parts
            ),
        )

    add_body(
        document,
        (
            "The percentile-based Risk_Score is calculated "
            "within the current analyzed population and "
            "should therefore not be interpreted as an "
            "absolute probability or as directly comparable "
            "across datasets."
        ),
    )

    add_body(
        document,
        (
            "No audit period was supplied in the source "
            "metadata. Recommended actions remain subject "
            "to management evaluation and human audit review."
        ),
    )

    # ============================================================
    # 10. AI / AGENTIC AUDIT METHODOLOGY
    # ============================================================

    add_heading(
        document,
        "10. AI / Agentic Audit Methodology",
        1,
    )

    agent_table = document.add_table(
        rows=1,
        cols=2,
    )

    set_cell_text(
        agent_table.rows[0].cells[0],
        "Agent",
        bold=True,
    )

    set_cell_text(
        agent_table.rows[0].cells[1],
        "Responsibility",
        bold=True,
    )

    agent_rows = [

        (
            "Planner Agent",
            (
                "Plans the sequence of audit analysis and "
                "report-generation tasks."
            ),
        ),

        (
            "Data Agent",
            (
                "Processes the current uploaded dataset "
                "through the validated audit engine and "
                "supplies the resulting audit data to "
                "downstream agents."
            ),
        ),

        (
            "Risk Agent",
            (
                "Analyzes the validated integrated-risk "
                "and ML-risk results."
            ),
        ),

        (
            "Findings Agent",
            (
                "Analyzes active audit findings and prepares "
                "associated management action recommendations."
            ),
        ),

        (
            "Report Writer Agent",
            (
                "Uses the LLM when available to generate "
                "professional audit narrative while "
                "preserving validated numerical results."
            ),
        ),

        (
            "Validation Agent",
            (
                "Checks generated report data against "
                "validated source results before finalization."
            ),
        ),
    ]

    for agent, responsibility in agent_rows:

        cells = (
            agent_table.add_row().cells
        )

        set_cell_text(
            cells[0],
            agent,
        )

        set_cell_text(
            cells[1],
            responsibility,
        )

    style_table(
        agent_table,
        widths=[
            1.8,
            5.3,
        ],
    )

    add_heading(
        document,
        "Report Validation Status",
        2,
    )

    add_two_column_table(
        document,
        [

            (
                "Validation Status",
                validation.get(
                    "status",
                    "NOT AVAILABLE",
                ),
            ),

            (
                "Validation Errors",
                format_number(
                    len(
                        validation.get(
                            "errors",
                            [],
                        )
                        or []
                    )
                ),
            ),

            (
                "Validation Warnings",
                format_number(
                    len(
                        validation.get(
                            "warnings",
                            [],
                        )
                        or []
                    )
                ),
            ),
        ],
    )

    # ============================================================
    # 11. REPORT BASIS & APPENDIX
    # ============================================================

    add_heading(
        document,
        "11. Report Basis & Appendix",
        1,
    )

    add_body(
        document,
        (
            "Source of Truth: Numerical results in this report "
            "are derived from validated audit outputs produced "
            "by the existing machine-learning and continuous-"
            "auditing engine."
        ),
    )

    add_two_column_table(
        document,
        [

            (
                "Current Audit Population",
                (
                    f"{current_population:,} "
                    "transactions"
                ),
            ),

            (
                "Source Dataset",
                str(source_file),
            ),

            (
                "Reference Model",
                str(model_name),
            ),

            (
                "Reference Model Population",
                (
                    format_number(
                        reference_training
                    )
                    if reference_training is not None
                    else "Not available"
                ),
            ),

            (
                "Reference Development Population",
                (
                    format_number(
                        reference_development
                    )
                    if reference_development is not None
                    else "Not available"
                ),
            ),

            (
                "Reference Test Population",
                (
                    format_number(
                        reference_test
                    )
                    if reference_test is not None
                    else "Not available"
                ),
            ),

            (
                "Risk Score Scale",
                str(
                    risk_score_scale
                ),
            ),

            (
                "ML HIGH Threshold",
                f"Risk_Score >= {ml_threshold}",
            ),

            (
                "Quality Control",
                str(
                    metadata.get(
                        "qc_status",
                        "PASSED",
                    )
                ),
            ),

            (
                "Generated Report Validation",
                str(
                    validation.get(
                        "status",
                        "NOT AVAILABLE",
                    )
                ),
            ),
        ],
    )

    # ============================================================
    # 11.1 RULE CATALOGUE
    # ============================================================

    add_heading(
        document,
        "11.1 Rule Catalogue & Automated Test Criteria",
        2,
    )

    rule_rows = [

        (
            "BR-001",
            "High-value transaction with missing E-Way Bill",
            "> ₹50,000 and EWB missing",
        ),

        (
            "BR-002",
            "Manual transaction without supervisor signoff",
            "Manual entry and supervisor signoff absent",
        ),

        (
            "BR-003",
            "Potential duplicate transaction",
            "Potential duplicate within defined 24-hour condition",
        ),

        (
            "BR-004",
            "Warehouse quantity mismatch",
            "Absolute quantity variance exceeds 5% of warehouse stock",
        ),

        (
            "BR-005",
            "Weekend transaction without justification",
            "Weekend transaction and justification not provided",
        ),

        (
            "BR-006",
            "GST calculation discrepancy",
            "GST amount differs from Base Amount × GST Rate beyond ₹0.01 tolerance",
        ),

        (
            "BR-007",
            "Vendor / GSTIN verification",
            "Vendor/GSTIN/state-code/filing validation condition not fully satisfied",
        ),

        (
            "BR-008",
            "ML risk-score threshold",
            f"Risk_Score >= {ml_threshold}",
        ),

        (
            "BR-010",
            "Discount approval control",
            "Discount > 30% and CFO approval not obtained",
        ),

        (
            "BR-013",
            "TDS compliance",
            "TDS applicable and required but not deducted",
        ),

        (
            "BR-014",
            "MSME payment timeliness",
            "Eligible Micro/Small MSME payment exceeds applicable 15/45-day condition",
        ),

        (
            "BR-015",
            "ITC / GSTR-2B mismatch",
            "ITC mismatch amount > 0",
        ),

        (
            "BR-016",
            "HSN validation",
            "HSN validation status is not valid",
        ),

        (
            "BR-017",
            "Tax type validation",
            "Tax-type validation condition fails",
        ),
    ]

    rule_table = document.add_table(
        rows=1,
        cols=3,
    )

    for index, header in enumerate(
        [
            "Rule",
            "Control Test",
            "Automated Failure Condition",
        ]
    ):

        set_cell_text(
            rule_table.rows[0].cells[index],
            header,
            bold=True,
            size=8,
        )

    for rule, control, condition in rule_rows:

        cells = (
            rule_table.add_row().cells
        )

        set_cell_text(
            cells[0],
            rule,
            size=8,
        )

        set_cell_text(
            cells[1],
            control,
            size=8,
        )

        set_cell_text(
            cells[2],
            condition,
            size=8,
        )

    style_table(
        rule_table,
        widths=[
            0.7,
            2.5,
            3.9,
        ],
    )

    add_body(
        document,
        (
            "Rule criteria above reproduce the automated "
            "conditions documented in the source project. "
            "They are presented as analytics test criteria, "
            "not as independent legal opinions. BR-009, "
            "BR-011 and BR-012 were inactive and were not "
            "included in the active finding population."
        ),
    )

    # ============================================================
    # 11.2 VALIDATION RESULTS
    # ============================================================

    add_heading(
        document,
        "11.2 Validation Results",
        2,
    )

    validation_table = document.add_table(
        rows=1,
        cols=2,
    )

    set_cell_text(
        validation_table.rows[0].cells[0],
        "Validation Item",
        bold=True,
    )

    set_cell_text(
        validation_table.rows[0].cells[1],
        "Result",
        bold=True,
    )

    validation_rows = [

        (
            "Generated report validation status",
            validation.get(
                "status",
                "NOT AVAILABLE",
            ),
        ),

        (
            "Validation errors",
            len(
                validation.get(
                    "errors",
                    [],
                )
                or []
            ),
        ),

        (
            "Validation warnings",
            len(
                validation.get(
                    "warnings",
                    [],
                )
                or []
            ),
        ),

        (
            "Current audit population",
            format_number(
                current_population
            ),
        ),

        (
            "Current finding count",
            format_number(
                active_findings
            ),
        ),
    ]

    for key, value in validation_rows:

        cells = (
            validation_table.add_row().cells
        )

        set_cell_text(
            cells[0],
            key,
        )

        set_cell_text(
            cells[1],
            value,
        )

    style_table(
        validation_table,
        widths=[
            4.5,
            2.5,
        ],
    )

    # ============================================================
    # 11.3 HUMAN REVIEW
    # ============================================================

    add_heading(
        document,
        "11.3 Human Review & Approval",
        2,
    )

    add_body(
        document,
        (
            "This report is an automated audit-analytics "
            "deliverable. Before use as a formal internal-"
            "audit communication, an authorized auditor "
            "should review the underlying evidence, validate "
            "the applicability of each rule, assess root "
            "cause and impact, obtain management responses, "
            "agree target dates where applicable, and approve "
            "the final report."
        ),
    )

    # ============================================================
    # FINAL SAVE
    # ============================================================

    output_path = Path(
        output_path
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Save safely. If the default report is open/locked in Word,
    # automatically write a timestamped copy instead of failing the audit.
    # Final professional presentation pass. No audit calculations are changed.
    professionalize_document(document)

    try:
        document.save(
            str(output_path)
        )
    except PermissionError:
        from datetime import datetime

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        fallback_path = output_path.with_name(
            f"Final_Audit_Report_{timestamp}.docx"
        )

        document.save(
            str(fallback_path)
        )

        output_path = fallback_path

        print(
            f"WARNING: Default report file is locked. "
            f"Saved new report as: {output_path.name}"
        )

    return str(
        output_path
    )

    