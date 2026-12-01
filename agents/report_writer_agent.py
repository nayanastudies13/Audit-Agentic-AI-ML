import os
import json
import re
import time

from dotenv import load_dotenv
from google import genai


class ReportWriterAgent:
    """
    Report Writer Agent

    Uses the validated audit-engine output as the source of truth.

    Responsibilities:
    - Generate professional audit narrative.
    - Optionally use Gemini for narrative generation.
    - Never calculate or invent audit results.
    - Validate generated numerical facts.
    - Fall back to a deterministic narrative if Gemini is
      unavailable or produces invalid content.
    """

    REQUIRED_KEYS = [
        "executive_summary",
        "audit_scope",
        "overall_risk_assessment",
        "risk_analysis",
        "audit_conclusion",
        "important_limitations",
    ]

    PRIMARY_MODEL = "gemini-3.6-flash"

    MAX_RETRIES = 3
    BASE_DELAY = 3

    FORBIDDEN_PHRASES = [
        "confirmed fraud",
        "committed fraud",
        "proved fraud",
        "guaranteed fraud",
        "intentional misconduct",
        "financial loss occurred",
        "financial loss was caused",
        "overlap between",
        "overlapping population",
        "intersection between",
        "intersecting population",
        "significant control exceptions",
        "ensure statutory compliance",
        "independent analytical signal",
    ]

    def __init__(self):

        load_dotenv()

        api_key = os.getenv("GEMINI_API_KEY")

        self.client = None

        if api_key:
            self.client = genai.Client(
                api_key=api_key,
                http_options={"timeout": 30000}
            )

        self.model = self.PRIMARY_MODEL

    # ============================================================
    # JSON CLEANING
    # ============================================================

    def _clean_json_response(self, text):

        if not text:
            raise ValueError(
                "Gemini returned an empty response."
            )

        text = text.strip()

        text = re.sub(
            r"^```(?:json)?\s*",
            "",
            text,
            flags=re.IGNORECASE
        )

        text = re.sub(
            r"\s*```$",
            "",
            text
        )

        start = text.find("{")
        end = text.rfind("}")

        if start == -1 or end == -1:
            raise ValueError(
                "Gemini response does not contain "
                "a valid JSON object."
            )

        return text[start:end + 1]

    # ============================================================
    # STRUCTURE VALIDATION
    # ============================================================

    def _validate_narrative_structure(self, narrative):

        if not isinstance(narrative, dict):
            raise ValueError(
                "Narrative response must be a JSON object."
            )

        missing = [
            key
            for key in self.REQUIRED_KEYS
            if key not in narrative
        ]

        if missing:
            raise ValueError(
                "Missing narrative sections: "
                + ", ".join(missing)
            )

        unexpected = [
            key
            for key in narrative.keys()
            if key not in self.REQUIRED_KEYS
        ]

        if unexpected:
            raise ValueError(
                "Unexpected narrative sections: "
                + ", ".join(unexpected)
            )

        for key in self.REQUIRED_KEYS:

            if not isinstance(
                narrative[key],
                str
            ):
                raise ValueError(
                    f"Section '{key}' must contain text."
                )

            if not narrative[key].strip():
                raise ValueError(
                    f"Section '{key}' is empty."
                )

        return True

    # ============================================================
    # SANITIZATION
    # ============================================================

    def _sanitize_narrative(self, narrative):

        replacements = {
            "intentional misconduct":
                "deliberate wrongdoing",

            "Intentional Misconduct":
                "Deliberate Wrongdoing",

            "Intentional misconduct":
                "Deliberate wrongdoing",

            "overlap between":
                "shared transaction membership between",

            "Overlap Between":
                "Shared Transaction Membership Between",

            "Overlap between":
                "Shared Transaction Membership Between",

            "overlapping population":
                "shared transaction population",

            "Overlapping Population":
                "Shared Transaction Population",

            "Overlapping population":
                "Shared Transaction Population",

            "intersection between":
                "shared transaction membership between",

            "Intersection Between":
                "Shared Transaction Membership Between",

            "Intersection between":
                "Shared Transaction Membership Between",

            "intersecting population":
                "shared transaction population",

            "Intersecting Population":
                "Shared Transaction Population",

            "Intersecting population":
                "Shared Transaction Population",

            "significant control exceptions":
                "automated control exceptions",

            "Significant Control Exceptions":
                "Automated Control Exceptions",

            "Significant control exceptions":
                "Automated Control Exceptions",

            "ensure statutory compliance":
                "support compliance review",

            "Ensure Statutory Compliance":
                "Support Compliance Review",

            "Ensure statutory compliance":
                "Support Compliance Review",

            "independent analytical signal":
                "separate analytical view",

            "Independent Analytical Signal":
                "Separate Analytical View",

            "Independent analytical signal":
                "Separate Analytical View",

            "final final held-out":
                "final held-out",
        }

        cleaned = {}

        for key, value in narrative.items():

            text = str(value)

            for old, new in replacements.items():
                text = text.replace(old, new)

            cleaned[key] = text

        return cleaned

    # ============================================================
    # FORBIDDEN CLAIM VALIDATION
    # ============================================================

    def _validate_forbidden_phrases(self, narrative):

        complete_text = " ".join(
            str(narrative[key])
            for key in self.REQUIRED_KEYS
        ).lower()

        found = []

        for phrase in self.FORBIDDEN_PHRASES:

            if phrase.lower() in complete_text:
                found.append(phrase)

        if found:
            raise ValueError(
                "Unsupported audit claim(s) detected: "
                + ", ".join(found)
            )

        return True

    # ============================================================
    # NUMBER NORMALIZATION
    # ============================================================

    def _number_from_text(self, value):

        return int(
            value.replace(",", "").strip()
        )

    # ============================================================
    # AVERAGE RISK SCORE VALIDATION
    # ============================================================

    def _validate_numerical_facts(
        self,
        narrative,
        metadata
    ):

        complete_text = " ".join(
            str(narrative[key])
            for key in self.REQUIRED_KEYS
        )

        expected_average = metadata.get(
            "average_ml_risk_score"
        )

        if expected_average is not None:

            expected_average = float(
                expected_average
            )

            pattern = (
                r"average\s+ML\s+risk\s+score"
                r"\s*(?:was|is|of|:)?\s*"
                r"([0-9]+(?:\.[0-9]+)?)"
            )

            matches = re.findall(
                pattern,
                complete_text,
                flags=re.IGNORECASE
            )

            for generated_value in matches:

                generated_number = float(
                    generated_value
                )

                if abs(
                    generated_number -
                    expected_average
                ) > 0.01:

                    raise ValueError(
                        "Average ML Risk Score mismatch. "
                        f"Expected: "
                        f"{expected_average:.2f}; "
                        f"Generated: "
                        f"{generated_value}"
                    )

        # Risk score must not be presented as
        # probability or confidence.

        probability_terms = [
            "probability of fraud",
            "fraud probability",
            "probability that a transaction is fraudulent",
            "confidence of fraud",
            "likelihood of fraud",
            "chance of fraud",
            "risk score represents probability",
            "risk score is a probability",
            "risk score represents confidence",
            "risk score is a confidence score",
        ]

        lower_text = complete_text.lower()

        detected = [
            phrase
            for phrase in probability_terms
            if phrase in lower_text
        ]

        if detected:
            raise ValueError(
                "Unsupported Risk Score interpretation: "
                + ", ".join(detected)
            )

        return True

    # ============================================================
    # POPULATION VALIDATION
    # ============================================================

    def _validate_population_facts(
        self,
        narrative,
        metadata
    ):

        report_population = metadata.get(
            "report_population"
        )

        if report_population is None:
            raise ValueError(
                "Report population is missing from metadata."
            )

        report_population = int(
            report_population
        )

        scope_text = narrative.get(
            "audit_scope",
            ""
        )

        # --------------------------------------------------------
        # Current report population
        # --------------------------------------------------------

        current_patterns = [
            r"current\s+(?:audit|report)\s+population"
            r"\s*(?:is|of|=|:)?\s*([0-9,]+)",

            r"report\s+population"
            r"\s*(?:is|of|=|:)?\s*([0-9,]+)",

            r"uploaded\s+(?:dataset|population)"
            r"\s*(?:contains|has|is|of|=|:)?\s*([0-9,]+)"
        ]

        for pattern in current_patterns:

            matches = re.findall(
                pattern,
                scope_text,
                flags=re.IGNORECASE
            )

            for generated in matches:

                generated_number = (
                    self._number_from_text(
                        generated
                    )
                )

                if generated_number != report_population:

                    raise ValueError(
                        "Current report population mismatch. "
                        f"Expected: "
                        f"{report_population:,}; "
                        f"Generated: "
                        f"{generated_number:,}"
                    )

        # --------------------------------------------------------
        # Reference population validation
        # --------------------------------------------------------
        #
        # These are optional because a newly uploaded dataset
        # is NOT automatically the original held-out population.
        #
        # If the narrative mentions them, they must match the
        # validated reference-model metadata.
        # --------------------------------------------------------

        reference_values = {
            "reference_training_population": (
                "reference\s+(?:model\s+)?training\s+population"
            ),
            "reference_development_population": (
                "reference\s+development\s+population"
            ),
            "reference_test_population": (
                "reference\s+(?:test|held-out)\s+population"
            ),
        }

        for metadata_key, phrase_pattern in (
            reference_values.items()
        ):

            expected = metadata.get(
                metadata_key
            )

            if expected is None:
                continue

            pattern = (
                phrase_pattern
                + r"\s*(?:is|of|=|:)?\s*"
                + r"([0-9,]+)"
            )

            matches = re.findall(
                pattern,
                scope_text,
                flags=re.IGNORECASE
            )

            for generated in matches:

                generated_number = (
                    self._number_from_text(
                        generated
                    )
                )

                if generated_number != int(expected):

                    raise ValueError(
                        f"{metadata_key} mismatch. "
                        f"Expected: {int(expected):,}; "
                        f"Generated: {generated_number:,}"
                    )

        return True

    # ============================================================
    # MANAGEMENT CLAIM VALIDATION
    # ============================================================

    def _validate_management_claims(
        self,
        narrative
    ):

        complete_text = " ".join(
            str(narrative[key])
            for key in self.REQUIRED_KEYS
        ).lower()

        completion_claims = [
            "management completed",
            "management has completed",
            "actions have been implemented",
            "actions were implemented",
            "corrective actions were completed",
            "recommendations were implemented",
            "management resolved",
            "issues were resolved",
            "remediation was completed",
            "remediation has been completed",
        ]

        detected = [
            phrase
            for phrase in completion_claims
            if phrase in complete_text
        ]

        if detected:

            raise ValueError(
                "Unsupported management completion claim: "
                + ", ".join(detected)
            )

        return True

    # ============================================================
    # COMPLETE VALIDATION
    # ============================================================

    def _validate_narrative(
        self,
        narrative,
        metadata
    ):

        self._validate_narrative_structure(
            narrative
        )

        self._validate_forbidden_phrases(
            narrative
        )

        self._validate_numerical_facts(
            narrative,
            metadata
        )

        self._validate_population_facts(
            narrative,
            metadata
        )

        self._validate_management_claims(
            narrative
        )

        return True

    # ============================================================
    # GEMINI PROMPT
    # ============================================================

    def _build_prompt(self, data):

        metadata = data["metadata"]
        risk = data["risk_analysis"]
        findings = data["findings"]
        management_actions = data[
            "management_actions"
        ]

        return f"""
You are the Report Writer Agent in an AI-enabled
Continuous Auditing and Machine Learning risk
assessment system.

Generate a professional internal audit analytics
narrative using ONLY the validated information supplied
below.

The Python audit-engine output is the SOURCE OF TRUTH.

Do not modify, recalculate, reinterpret or invent
numerical values.

Do not invent:
- findings
- root causes
- financial outcomes
- audit periods
- management responses
- legal conclusions
- regulatory conclusions
- management completion
- unsupported relationships between ML and CA results

============================================================
CURRENT AUDIT POPULATION
============================================================

The uploaded dataset represents the CURRENT audit population.

Current report population:
{metadata.get("report_population")}

Source file:
{metadata.get("source_file")}

Do NOT call the current uploaded dataset the original
unseen test population unless the supplied metadata
explicitly says that it is.

============================================================
REFERENCE MODEL INFORMATION
============================================================

Reference training population:
{metadata.get("reference_training_population")}

Reference development population:
{metadata.get("reference_development_population")}

Reference test population:
{metadata.get("reference_test_population")}

These values describe the reference model and its
development/evaluation methodology.

They are NOT automatically the current uploaded
audit population.

============================================================
CURRENT VALIDATED RESULTS
============================================================

CA FAIL:
{metadata.get("ca_fail")}

CA PASS:
{metadata.get("ca_pass")}

Integrated HIGH:
{metadata.get("integrated_high")}

Integrated LOW:
{metadata.get("integrated_low")}

ML HIGH:
{metadata.get("ml_high")}

ML NORMAL:
{metadata.get("ml_normal")}

Average ML Risk Score:
{metadata.get("average_ml_risk_score")}

Rule-failure instances:
{metadata.get("rule_violations")}

Active findings:
{metadata.get("active_findings")}

Management action recommendations:
{metadata.get("management_actions")}

Quality Control Status:
{metadata.get("qc_status")}

============================================================
RISK SCORE
============================================================

Risk_Score:
- ranges from 0 to 100
- is percentile-based
- ML HIGH is defined by Risk_Score >= 80
- is NOT a probability
- is NOT a confidence measure
- is NOT a monetary amount
- is NOT an estimate of financial loss

============================================================
CONTINUOUS AUDITING LOGIC
============================================================

CA FAIL means:

CA_Rule_Violation_Count > 0

Integrated HIGH means:

Risk_Score >= 80
OR
CA_Rule_Violation_Count > 0

Integrated LOW means the above condition is not
satisfied.

ML classification and CA classification are separate
analytical views.

Do not estimate the number of transactions shared by
the ML and CA classifications unless explicit
transaction-level evidence is supplied.

============================================================
RULE-FAILURE INSTANCES
============================================================

The value supplied as rule-failure instances represents
individual rule-level exceptions.

It does not necessarily represent unique transactions.

A single transaction may contribute to multiple
rule-failure instances.

============================================================
FINDINGS
============================================================

The supplied findings are the findings generated from
the current audit-engine run.

Do not create additional findings.

Findings represent automated analytical control
exceptions or risk indicators requiring human review.

Do not present an automated finding as an assurance
opinion.

Do not determine root cause unless explicit root-cause
evidence is supplied.

When root cause is not supplied, state that it requires
management investigation and auditor validation.

============================================================
MANAGEMENT ACTIONS
============================================================

The supplied management actions are recommendations.

Do not state that they have been implemented,
completed, accepted or remediated unless explicitly
supported by source data.

============================================================
AUDIT PERIOD
============================================================

No audit period should be invented.

If no audit period is supplied, state that the audit
period was not specified in the supplied metadata.

============================================================
RISK ANALYSIS DATA
============================================================

{json.dumps(risk, indent=2, default=str)}

============================================================
FINDINGS DATA
============================================================

{json.dumps(findings, indent=2, default=str)}

============================================================
MANAGEMENT ACTION DATA
============================================================

{json.dumps(management_actions, indent=2, default=str)}

============================================================
WRITING REQUIREMENTS
============================================================

Use professional internal-audit language.

The writing must be:
- precise
- conservative
- evidence-based
- management-friendly
- technically accurate

Do not exaggerate automated results.

Do not introduce unsupported legal or regulatory
conclusions.

Do not state or imply:
- fraud
- deliberate wrongdoing
- confirmed financial loss
- statutory compliance assurance
- independent assurance

When discussing ML and CA results, describe them as
separate analytical views.

When discussing findings, use language such as:
"automated analytical control exceptions"

or:

"risk indicators requiring human review."

When discussing root cause, use:

"Root cause was not determined through automated
analytics and requires management investigation and
auditor validation."

When discussing management actions, use:

"recommended management actions"

or:

"management should evaluate and implement appropriate
corrective measures."

============================================================
OUTPUT FORMAT
============================================================

Return ONLY valid JSON.

Do not return Markdown.

Do not return code fences.

Do not include commentary outside the JSON.

Return EXACTLY these six keys:

{{
    "executive_summary": "...",
    "audit_scope": "...",
    "overall_risk_assessment": "...",
    "risk_analysis": "...",
    "audit_conclusion": "...",
    "important_limitations": "..."
}}

============================================================
SECTION REQUIREMENTS
============================================================

executive_summary:

Summarize the CURRENT report population, current CA
results, current ML results, integrated classification,
rule-failure instances, findings and recommended
management actions.

audit_scope:

Clearly identify the CURRENT uploaded audit population.

If reference model populations are mentioned, clearly
label them as reference populations.

Do not describe a new uploaded dataset as the original
unseen test population unless explicitly supported.

overall_risk_assessment:

Explain the current CA, ML and Integrated Risk results
without unsupported population comparisons.

risk_analysis:

Explain Risk_Score, the >=80 ML HIGH threshold,
average ML Risk Score, rule-failure instances and
active findings.

Clearly distinguish rule-failure instances from unique
transactions.

audit_conclusion:

Provide a conservative conclusion based only on the
supplied evidence.

State that automated results require auditor review.

important_limitations:

Mention:
- current uploaded dataset scope
- analytical nature of Risk_Score
- absence of automated root-cause determination
- absence of automated business-impact determination
- audit-period limitations
- need for human audit review
- reference-model limitations where relevant

Generate ONLY the six-section JSON object.
"""

    # ============================================================
    # GEMINI API CALL
    # ============================================================

    def _call_gemini_once(
        self,
        model,
        prompt
    ):

        if self.client is None:

            raise RuntimeError(
                "GEMINI_API_KEY is not configured."
            )

        response = self.client.models.generate_content(
            model=model,
            contents=prompt,
            config={
                "temperature": 0.2,
                "response_mime_type": "application/json",
            }
        )

        if response is None:

            raise RuntimeError(
                "Gemini returned no response."
            )

        text = getattr(
            response,
            "text",
            None
        )

        if not text:

            raise RuntimeError(
                "Gemini returned no text."
            )

        return text

    # ============================================================
    # RETRYABLE ERROR
    # ============================================================

    def _is_retryable_error(self, error):

        message = str(error).lower()

        retryable_terms = [
            "503",
            "service unavailable",
            "high demand",
            "429",
            "too many requests",
            "rate limit",
            "resource exhausted",
            "500",
            "internal server error",
            "504",
            "deadline exceeded",
            "timeout",
        ]

        return any(
            term in message
            for term in retryable_terms
        )

    # ============================================================
    # GEMINI RETRY
    # ============================================================

    def _call_with_retry(
        self,
        model,
        prompt
    ):

        last_error = None

        for attempt in range(
            1,
            self.MAX_RETRIES + 1
        ):

            try:

                print(
                    f"  Gemini attempt "
                    f"{attempt}/{self.MAX_RETRIES} "
                    f"using {model}..."
                )

                return self._call_gemini_once(
                    model,
                    prompt
                )

            except Exception as error:

                last_error = error

                print(
                    f"  WARNING: Gemini request failed: "
                    f"{error}"
                )

                if not self._is_retryable_error(
                    error
                ):
                    raise

                if attempt < self.MAX_RETRIES:

                    delay = (
                        self.BASE_DELAY
                        * (2 ** (attempt - 1))
                    )

                    print(
                        f"  Retrying in "
                        f"{delay} seconds..."
                    )

                    time.sleep(delay)

        raise last_error

    # ============================================================
    # OFFLINE FALLBACK
    # ============================================================

    def _offline_fallback(self, data):

        metadata = data["metadata"]

        findings = data["findings"]

        management_actions = data[
            "management_actions"
        ]

        # --------------------------------------------------------
        # Required current values
        # --------------------------------------------------------

        report_population = metadata.get(
            "report_population"
        )

        if report_population is None:
            raise ValueError(
                "Missing report_population in metadata."
            )

        ca_fail = metadata.get("ca_fail")
        ca_pass = metadata.get("ca_pass")

        integrated_high = metadata.get(
            "integrated_high"
        )

        integrated_low = metadata.get(
            "integrated_low"
        )

        ml_high = metadata.get("ml_high")
        ml_normal = metadata.get("ml_normal")

        average_score = metadata.get(
            "average_ml_risk_score"
        )

        rule_violations = metadata.get(
            "rule_violations"
        )

        active_findings = metadata.get(
            "active_findings"
        )

        management_count = metadata.get(
            "management_actions"
        )

        # --------------------------------------------------------
        # Fail early instead of silently using old defaults.
        # --------------------------------------------------------

        required_values = {
            "ca_fail": ca_fail,
            "ca_pass": ca_pass,
            "integrated_high": integrated_high,
            "integrated_low": integrated_low,
            "ml_high": ml_high,
            "ml_normal": ml_normal,
            "rule_violations": rule_violations,
            "active_findings": active_findings,
            "management_actions": management_count,
        }

        missing = [
            key
            for key, value in required_values.items()
            if value is None
        ]

        if missing:

            raise ValueError(
                "Missing validated audit values: "
                + ", ".join(missing)
            )

        # --------------------------------------------------------
        # Current population percentages
        # --------------------------------------------------------

        high_percentage = (
            (integrated_high / report_population)
            * 100
            if report_population
            else 0
        )

        low_percentage = (
            (integrated_low / report_population)
            * 100
            if report_population
            else 0
        )

        # --------------------------------------------------------
        # Executive summary
        # --------------------------------------------------------

        executive_summary = (
            f"The automated audit analytics were performed "
            f"on the current uploaded audit population of "
            f"{report_population:,} transactions. The "
            f"validated results identified "
            f"{integrated_high:,} Integrated HIGH and "
            f"{integrated_low:,} Integrated LOW "
            f"classifications. Continuous-auditing analysis "
            f"classified {ca_fail:,} transactions as CA FAIL "
            f"and {ca_pass:,} as CA PASS. The machine-learning "
            f"assessment classified {ml_high:,} transactions "
            f"as ML HIGH and {ml_normal:,} as ML Normal. "
            f"The analysis identified {rule_violations:,} "
            f"individual rule-failure instances across "
            f"{active_findings} active findings. The identified "
            f"exceptions represent automated analytical results "
            f"requiring human review and evidence-based "
            f"assessment."
        )

        # --------------------------------------------------------
        # Audit scope
        # --------------------------------------------------------

        audit_scope = (
            f"The current audit report covers "
            f"{report_population:,} transactions from the "
            f"uploaded dataset "
            f"'{metadata.get('source_file', 'uploaded dataset')}'. "
        )

        reference_training = metadata.get(
            "reference_training_population"
        )

        reference_development = metadata.get(
            "reference_development_population"
        )

        reference_test = metadata.get(
            "reference_test_population"
        )

        if reference_training is not None:

            audit_scope += (
                f"The frozen reference model was developed "
                f"using a reference training population of "
                f"{int(reference_training):,} transactions. "
            )

        if reference_development is not None:

            audit_scope += (
                f"The reference development population "
                f"comprised {int(reference_development):,} "
                f"transactions. "
            )

        if reference_test is not None:

            audit_scope += (
                f"The reference held-out evaluation population "
                f"comprised {int(reference_test):,} transactions. "
            )

        audit_scope += (
            "The current uploaded population is treated as "
            "the reporting population for this audit run and "
            "should not be described as the original held-out "
            "test population unless explicitly identified as "
            "such by the source metadata."
        )

        # --------------------------------------------------------
        # Overall risk assessment
        # --------------------------------------------------------

        overall_risk_assessment = (
            f"Continuous-auditing rules classified "
            f"{ca_fail:,} transactions as CA FAIL and "
            f"{ca_pass:,} as CA PASS. The integrated risk "
            f"logic classified {integrated_high:,} transactions "
            f"as Integrated HIGH and {integrated_low:,} as "
            f"Integrated LOW. Separately, the machine-learning "
            f"assessment classified {ml_high:,} transactions "
            f"as ML HIGH and {ml_normal:,} as ML Normal. "
            f"The Integrated HIGH proportion of the current "
            f"report population is "
            f"{high_percentage:.2f}%, while Integrated LOW "
            f"represents {low_percentage:.2f}%. These are "
            f"validated analytical classifications and require "
            f"human review before any final audit determination."
        )

        # --------------------------------------------------------
        # Risk analysis
        # --------------------------------------------------------

        risk_analysis = (
            "The machine-learning assessment uses a Risk_Score "
            "on a 0–100 percentile-based analytical scale, "
            "with Risk_Score >= 80 defining ML HIGH. "
        )

        if average_score is not None:

            risk_analysis += (
                f"The average ML Risk Score across the current "
                f"report population was "
                f"{float(average_score):.2f}. "
            )

        risk_analysis += (
            f"The continuous-auditing analysis identified "
            f"{rule_violations:,} individual rule-failure "
            f"instances across {active_findings} active findings. "
            "Rule-failure instances are not necessarily unique "
            "transactions because a single transaction may fail "
            "multiple predefined rules. The ML and CA results "
            "represent separate analytical views."
        )

        # --------------------------------------------------------
        # Conclusion
        # --------------------------------------------------------

        audit_conclusion = (
            f"The automated analytics performed on the current "
            f"{report_population:,}-transaction audit population "
            f"identified {integrated_high:,} Integrated HIGH "
            f"classifications and {rule_violations:,} individual "
            f"rule-failure instances across "
            f"{active_findings} active findings. These results "
            f"represent automated analytical exceptions and risk "
            f"indicators requiring human review, supporting "
            f"evidence, and auditor assessment before any final "
            f"audit determination is made."
        )

        # --------------------------------------------------------
        # Limitations
        # --------------------------------------------------------

        important_limitations = (
            f"The analysis is restricted to the current "
            f"{report_population:,}-transaction uploaded audit "
            f"population. The Risk_Score is a 0–100 "
            "percentile-based analytical score, with "
            "Risk_Score >= 80 defining ML HIGH; it is not a "
            "probability, confidence measure, monetary amount, "
            "or estimate of impact. Root cause and business "
            "impact were not determined through automated "
            "analytics. No audit period should be inferred "
            "where one is not supplied in the source metadata. "
            f"The {management_count} management actions are "
            "recommendations subject to management evaluation "
            "and human audit review."
        )

        return {
            "executive_summary":
                executive_summary,

            "audit_scope":
                audit_scope,

            "overall_risk_assessment":
                overall_risk_assessment,

            "risk_analysis":
                risk_analysis,

            "audit_conclusion":
                audit_conclusion,

            "important_limitations":
                important_limitations,
        }

    # ============================================================
    # GENERATE
    # ============================================================

    def generate(self, data):

        metadata = data["metadata"]

        prompt = self._build_prompt(data)

        # --------------------------------------------------------
        # GEMINI
        # --------------------------------------------------------

        if self.client is not None:

            try:

                raw_response = self._call_with_retry(
                    self.PRIMARY_MODEL,
                    prompt
                )

                cleaned_json = (
                    self._clean_json_response(
                        raw_response
                    )
                )

                narrative = json.loads(
                    cleaned_json
                )

                # Validate Gemini output BEFORE sanitization.
                self._validate_narrative(
                    narrative,
                    metadata
                )

                # Sanitize language only after validation.
                narrative = (
                    self._sanitize_narrative(
                        narrative
                    )
                )

                # Validate again.
                self._validate_narrative(
                    narrative,
                    metadata
                )

                print(
                    "  OK Gemini narrative generated "
                    "and validated."
                )

                return narrative

            except Exception as error:

                print("\n" + "-" * 70)
                print("WARNING: GEMINI NARRATIVE REJECTED")
                print("-" * 70)
                print(f"Reason: {error}")
                print(
                    "Validated audit source data "
                    "was not changed."
                )
                print("-" * 70)

        else:

            print(
                "\n  WARNING: GEMINI_API_KEY not configured."
            )

        # --------------------------------------------------------
        # OFFLINE FALLBACK
        # --------------------------------------------------------

        print(
            "\n  OK Using deterministic "
            "validated narrative fallback."
        )

        narrative = self._offline_fallback(
            data
        )

        self._validate_narrative(
            narrative,
            metadata
        )

        print(
            "  OK Offline narrative passed validation."
        )

        return narrative

    # ============================================================
    # BACKWARD COMPATIBILITY
    # ============================================================

    def generate_narrative(self, data):

        return self.generate(data)