import re


TRIAL_REGISTRY_PATTERNS = {
    "ClinicalTrials.gov": r"\bNCT\d{8}\b",
    "ISRCTN": r"\bISRCTN\d{8}\b",
    "CTRI": r"\bCTRI/\d{4}/\d{2}/\d{6}\b",
    "ANZCTR": r"\bACTRN\d{14}\b",
    "ChiCTR": r"\bChiCTR\d{10}\b"
}


def detect_trial_registration(sections):
    evidence = []
    seen = set()

    for section_name, section_text in sections.items():

        if section_name == "references":
            continue

        normalized_text = re.sub(
            r"\s+",
            " ",
            section_text
        ).strip()

        for registry, pattern in (
            TRIAL_REGISTRY_PATTERNS.items()
        ):
            for match in re.finditer(
                pattern,
                normalized_text,
                flags=re.IGNORECASE
            ):
                registration_id = match.group().upper()

                evidence_key = (
                    section_name,
                    registration_id
                )

                if evidence_key in seen:
                    continue

                seen.add(evidence_key)

                context_start = max(
                    0,
                    match.start() - 100
                )

                context_end = min(
                    len(normalized_text),
                    match.end() + 100
                )

                evidence.append({
                    "registry": registry,
                    "registration_id": registration_id,
                    "section": section_name,
                    "context": normalized_text[
                        context_start:context_end
                    ]
                })

    registration_ids = list(dict.fromkeys(
        item["registration_id"]
        for item in evidence
    ))

    return {
        "detected": bool(evidence),
        "registration_ids": registration_ids,
        "evidence": evidence
    }


def evaluate_trial_registration(
    study_characters,
    registration_findings
):
    clinical_trial = study_characters.get(
        "clinical_trial", {}
    ).get("detected", False)

    systematic_review = study_characters.get(
        "systematic_review", {}
    ).get("detected", False)

    if systematic_review:

        applicability = "NOT_APPLICABLE"
        status = "NOT_TRIGGERED"
        reason = (
            "Clinical trial registration screening "
            "is not triggered for systematic reviews."
        )

    elif not clinical_trial:

        applicability = "NOT_APPLICABLE"
        status = "NOT_TRIGGERED"
        reason = (
            "No clinical trial indicators were detected."
        )

    elif registration_findings["detected"]:

        applicability = "APPLICABLE"
        status = "PASS_CANDIDATE"
        reason = (
            "A clinical trial registration identifier "
            "was detected. Registry verification "
            "is still required."
        )

    else:

        applicability = "APPLICABLE"
        status = "REVIEW"
        reason = (
            "Clinical trial indicators were detected, "
            "but no supported trial registration "
            "identifier was found."
        )

    return {
        "applicability": applicability,
        "status": status,
        "reason": reason,
        "registration_detected": (
            registration_findings["detected"]
        ),
        "registration_ids": (
            registration_findings["registration_ids"]
        ),
        "evidence": registration_findings["evidence"]
    }
