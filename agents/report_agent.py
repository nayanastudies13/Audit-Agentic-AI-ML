import os
import json

from dotenv import load_dotenv
from google import genai

from tools.audit_tools import (
    load_metadata,
    load_executive_summary,
    load_risk_distribution,
    load_findings,
    load_management_actions
)


# ------------------------------------------------------------
# LOAD ENVIRONMENT
# ------------------------------------------------------------

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found in .env"
    )


# ------------------------------------------------------------
# GEMINI CLIENT
# ------------------------------------------------------------

client = genai.Client(
    api_key=API_KEY
)


# ------------------------------------------------------------
# AUDIT REPORT AGENT
# ------------------------------------------------------------

class AuditReportAgent:

    def collect_context(self):

        context = {
            "metadata":
                load_metadata(),

            "executive_summary":
                load_executive_summary()
                .to_dict(orient="records"),

            "risk_distribution":
                load_risk_distribution()
                .to_dict(orient="records"),

            "findings":
                load_findings()
                .to_dict(orient="records"),

            "management_actions":
                load_management_actions()
                .to_dict(orient="records")
        }

        return context


    def generate_report(self):

        context = self.collect_context()

        prompt = f"""
You are an Audit Report Generation Agent.

Generate a professional audit report using ONLY
the validated information provided below.

IMPORTANT RULES:

1. Never invent numerical values.
2. Never change risk classifications.
3. Never create new audit findings.
4. Never invent audit evidence.
5. Never claim fraud unless explicitly supported
   by the provided data.
6. Clearly distinguish automated risk identification
   from human audit judgment.
7. Use the exact findings and management actions
   supplied in the data.
8. Preserve all important audit limitations.
9. Use professional audit terminology.
10. If information is missing, state that it is
    not available instead of guessing.

Generate these sections:

1. Executive Summary
2. Audit Scope
3. Overall Risk Assessment
4. Key Audit Findings
5. Risk Analysis
6. Management Action Plan
7. Audit Conclusion
8. Important Limitations

VALIDATED AUDIT DATA:

{json.dumps(context, indent=2, default=str)}
"""

        # ----------------------------------------------------
        # GEMINI INTERACTION
        # ----------------------------------------------------

        interaction = client.interactions.create(
            model="gemini-3.6-flash",
            input=prompt
        )

        return interaction.output_text


# ------------------------------------------------------------
# TEST
# ------------------------------------------------------------

if __name__ == "__main__":

    agent = AuditReportAgent()

    report = agent.generate_report()

    print("\n")
    print("=" * 80)
    print("AI GENERATED AUDIT REPORT")
    print("=" * 80)
    print(report)
    print("=" * 80)