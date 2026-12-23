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


def classify_registration_context(evidence):

    context = evidence["context"]

    identifier = evidence["registration_id"]

    # Isolate the sentence containing the identifier
    sentences = re.split(
        r"(?<=[.!?])\s+",
        context
    )

    sentence = next(
        (
            item for item in sentences
            if identifier.lower() in item.lower()
        ),
        context
    )

    previous_study_patterns = [
        r"\bprevious\s+(?:clinical\s+)?(?:trial|study)\b",
        r"\bprior\s+(?:clinical\s+)?(?:trial|study)\b",
        r"\bearlier\s+(?:clinical\s+)?(?:trial|study)\b",
        r"\bpreviously published\b",
        r"\bother trials?\b",
        r"\bincluded trials?\b",
        r"\bexternal trials?\b"
    ]

    current_study_patterns = [
        r"\bthis\s+(?:clinical\s+)?(?:trial|study)\b",
        r"\bthe present\s+(?:trial|study)\b",
        r"\bour\s+(?:trial|study)\b",
        r"\bthe trial was registered\b",
        r"\bthe study was registered\b",
        r"\bregistration number\s*:",
        r"\btrial registration\s*:",
        r"\bregistered as\b",
        r"\bregistered under\b",
        r"\bregistered with\b"
    ]

    if any(
        re.search(
            pattern,
            sentence,
            flags=re.IGNORECASE
        )
        for pattern in previous_study_patterns
    ):
        return "PREVIOUS_STUDY"

    if evidence["section"] in {
        "abstract",
        "methods",
        "ethics",
        "title"
    }:

        if any(
            re.search(
                pattern,
                sentence,
                flags=re.IGNORECASE
            )
            for pattern in current_study_patterns
        ):
            return "CURRENT_STUDY_CANDIDATE"

    return "UNCERTAIN"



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

    classified_evidence = []

    for item in registration_findings["evidence"]:

        classified_item = item.copy()

        classified_item["context_classification"] = (
            classify_registration_context(item)
        )

        classified_evidence.append(classified_item)

    current_study_ids = list(dict.fromkeys(
        item["registration_id"]
        for item in classified_evidence
        if item["context_classification"]
        == "CURRENT_STUDY_CANDIDATE"
    ))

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

    elif current_study_ids:

        applicability = "APPLICABLE"
        status = "PASS_CANDIDATE"

        reason = (
            "A registration identifier with possible "
            "current-study context was detected. "
            "Registry verification is still required."
        )

    elif registration_findings["detected"]:

        applicability = "APPLICABLE"
        status = "REVIEW"

        reason = (
            "Registration identifiers were detected, "
            "but their association with the current "
            "study could not be established."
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
        "current_study_ids": current_study_ids,
        "evidence": classified_evidence
    }
