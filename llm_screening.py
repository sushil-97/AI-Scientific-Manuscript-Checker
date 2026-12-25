from llm_provider import (
    generate_editorial_explanation
)

from llm_prompts import (
    SUPPORTED_FINDING_STATUSES
)


EDITORIAL_MODULE_MAPPING = {
    "ethics": "ethics",
    "ethics_approval": "ethics",
    "informed_consent": "informed_consent",
    "data_availability": "data_availability",
    "trial_registration": "clinical_trial_registration",
    "clinical_trial_registration": "clinical_trial_registration",
    "center_screening": "center_screening",
    "cam": "cam",
    "durc": "durc",
    "statistical_consistency": "statistical_consistency",
    "sample_size": "sample_size",
    "sample_size_consistency": "sample_size",
    "reproducibility": "reproducibility"
}


# ==================================================
# EXTRACT STRUCTURED EDITORIAL FINDINGS
# ==================================================

def extract_llm_editorial_findings(manuscript_report):

    if not isinstance(manuscript_report, dict):

        raise TypeError(
            "Manuscript report must be a dictionary."
        )

    findings = []

    seen = set()

    # --------------------------------------------------
    # REUSABLE FINDING VALIDATION
    # --------------------------------------------------

    def add_finding(module, status):

        if not isinstance(status, str):

            return

        if status not in SUPPORTED_FINDING_STATUSES:

            return

        key = (module, status)

        if key in seen:

            return

        seen.add(key)

        findings.append({
            "module": module,
            "status": status
        })

    # --------------------------------------------------
    # IDENTIFY REPORT SECTIONS
    # --------------------------------------------------

    report_sections = [manuscript_report]

    for section in manuscript_report.values():

        if isinstance(section, dict):

            report_sections.append(section)

    # --------------------------------------------------
    # EXTRACT EDITORIAL FINDINGS
    # --------------------------------------------------

    for section in report_sections:

        # Ethics and informed consent use
        # separate status fields.

        ethics_consent = section.get(
            "ethics_consent"
        )

        if isinstance(ethics_consent, dict):

            add_finding(
                "ethics",
                ethics_consent.get("ethics_status")
            )

            add_finding(
                "informed_consent",
                ethics_consent.get("consent_status")
            )

        # Existing generic editorial modules.

        for source_module, target_module in (
            EDITORIAL_MODULE_MAPPING.items()
        ):

            module_report = section.get(
                source_module
            )

            if not isinstance(module_report, dict):

                continue

            add_finding(
                target_module,
                module_report.get("status")
            )

    return findings

# ==================================================
# EXTRACT RETRIEVED GUIDELINE EVIDENCE
# ==================================================

def extract_llm_guidelines(rag_screening):

    if not isinstance(rag_screening, dict):

        return []

    if rag_screening.get("status") != "COMPLETED":

        return []

    guidelines = rag_screening.get(
        "retrieved_guidelines", []
    )

    if not isinstance(guidelines, list):

        return []

    return [
        guideline
        for guideline in guidelines
        if isinstance(guideline, dict)
    ]


# ==================================================
# BUILD LLM SCREENING REPORT
# ==================================================

def build_llm_screening_report(
    manuscript_report,
    rag_screening=None,
    enabled=False,
    authorize_external_transmission=False,
    model=None
):

    if enabled is not True:

        return generate_editorial_explanation(
            findings=[],
            enabled=False
        )

    if authorize_external_transmission is not True:

        return generate_editorial_explanation(
            findings=[],
            enabled=True,
            authorize_external_transmission=False
        )

    findings = extract_llm_editorial_findings(
        manuscript_report
    )

    if not findings:

        report = generate_editorial_explanation(
            findings=[],
            enabled=False
        )

        report["status"] = "NO_FINDINGS"

        report["reason"] = (
            "No supported structured editorial "
            "findings were available."
        )

        return report

    guidelines = extract_llm_guidelines(
        rag_screening
    )

    return generate_editorial_explanation(
        findings=findings,
        guidelines=guidelines,
        enabled=True,
        authorize_external_transmission=True,
        model=model
    )
