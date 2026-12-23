import re


ETHICS_CONTEXT_PATTERNS = {
    "EXEMPTION": [
        r"\b(?:ethics|ethical) approval was not required\b",
        r"\bexempt from (?:ethical|ethics) review\b"
    ],

    "WAIVER": [
        r"\b(?:informed )?consent was waived\b",
        r"\bwaiver of (?:informed )?consent\b",
        r"\bwaived the requirement for informed consent\b"
    ],

    "NEGATIVE": [
        r"\b(?:ethics|ethical) approval was not obtained\b",
        r"\b(?:ethics|ethical) approval was not granted\b",
        r"\b(?:informed |written )?consent was not obtained\b",
        r"\b(?:informed )?consent was not provided\b",
        r"\bno (?:ethics|ethical) approval was obtained\b",
        r"\bno informed consent was obtained\b",
        r"\bnot approved by\b"
    ],

    "PENDING": [
        r"\b(?:ethics|ethical) approval (?:is|was) pending\b",
        r"\b(?:ethics|ethical) approval has not yet been obtained\b",
        r"\bawaiting (?:ethics|ethical) approval\b",
        r"\binformed consent will be obtained\b"
    ],

    "POSITIVE": [
        r"\b(?:ethics|ethical) approval was obtained\b",
        r"\b(?:ethics|ethical) approval was granted\b",
        r"\b(?:written )?informed consent was obtained\b",
        r"\bwritten consent was obtained\b",
        r"\bapproved by\b",
        r"\bparticipants provided informed consent\b",
        r"\bparticipants gave informed consent\b"
    ]
}


def classify_ethics_context(sentence):

    normalized_sentence = re.sub(
        r"\s+",
        " ",
        sentence
    ).strip()

    matched_categories = []

    for category, patterns in ETHICS_CONTEXT_PATTERNS.items():

        if any(
            re.search(
                pattern,
                normalized_sentence,
                flags=re.IGNORECASE
            )
            for pattern in patterns
        ):
            matched_categories.append(category)

    if not matched_categories:
        return "UNCERTAIN"

    # A negative phrase such as "not approved by"
    # also contains the positive phrase "approved by".
    if "NEGATIVE" in matched_categories:
        return "NEGATIVE"

    if len(matched_categories) > 1:
        return "UNCERTAIN"

    return matched_categories[0]


def assess_ethics_evidence(evidence):

    classified_evidence = []

    for item in evidence:

        classified_item = item.copy()

        classified_item["context_classification"] = (
            classify_ethics_context(
                item.get("sentence", "")
            )
        )

        classified_evidence.append(classified_item)

    classifications = [
        item["context_classification"]
        for item in classified_evidence
    ]

    return {
        "positive_detected": (
            "POSITIVE" in classifications
        ),
        "negative_detected": (
            "NEGATIVE" in classifications
        ),
        "pending_detected": (
            "PENDING" in classifications
        ),
        "waiver_detected": (
            "WAIVER" in classifications
        ),
        "exemption_detected": (
            "EXEMPTION" in classifications
        ),
        "uncertain_detected": (
            "UNCERTAIN" in classifications
        ),
        "evidence": classified_evidence
    }
