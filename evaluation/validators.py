def validate_randomized_evidence(
    comparisons,
    expected_sections,
    expected_result,
    strict=False
):
    return any(
        matches_expected_sections(
            comparison,
            expected_sections,
            strict=strict
        )
        and comparison.get("result") == expected_result
        for comparison in comparisons
    )



def parse_strict_validation(value):
    normalized = value.strip().lower()

    if normalized == "true":
        return True

    if normalized == "false":
        return False

    raise ValueError(
        f"Invalid strict_validation value: {value!r}. "
        "Expected 'True' or 'False'."
    )


def matches_expected_sections(
    comparison,
    expected_sections,
    strict=False
):
    if not expected_sections:
        return False

    if comparison.get("role") != "RANDOMIZED":
        return False

    sections = comparison.get("sections", {})

    return (
        all(
            sections.get(section) == counts
            for section, counts in expected_sections.items()
        )
        and (
            not strict
            or set(sections) == set(expected_sections)
        )
    )


def classify_randomized_mismatch(
    comparisons,
    expected_sections,
    expected_result,
    strict=False
):
    if validate_randomized_evidence(
        comparisons,
        expected_sections,
        expected_result,
        strict=strict
    ):
        return None

    sections_match = any(
        matches_expected_sections(
            comparison,
            expected_sections,
            strict=strict
        )
        for comparison in comparisons
    )

    if sections_match:
        return "CLASSIFICATION_MISMATCH"

    return "EVIDENCE_MISMATCH"



def matches_screening_flow_evidence(
    screening_flow,
    expected_screened,
    expected_randomized,
    expected_difference
):
    if screening_flow is None:
        return False

    return (
        screening_flow.get("screened")
        == expected_screened
        and screening_flow.get("randomized")
        == expected_randomized
        and screening_flow.get("difference")
        == expected_difference
    )


def validate_screening_flow_evidence(
    screening_flow,
    expected_screened,
    expected_randomized,
    expected_difference,
    expected_result
):
    return (
        matches_screening_flow_evidence(
            screening_flow,
            expected_screened,
            expected_randomized,
            expected_difference
        )
        and screening_flow.get("interpretation")
        == expected_result
    )



def classify_screening_flow_mismatch(
    screening_flow,
    expected_screened,
    expected_randomized,
    expected_difference,
    expected_result
):

    # Handle negative evaluation cases.
    if expected_result == "NOT_EVALUATED":

        if screening_flow is None:
            return None

        return "UNEXPECTED_EVIDENCE"

    # Handle positive evaluation cases.
    if validate_screening_flow_evidence(
        screening_flow,
        expected_screened,
        expected_randomized,
        expected_difference,
        expected_result
    ):
        return None

    if matches_screening_flow_evidence(
        screening_flow,
        expected_screened,
        expected_randomized,
        expected_difference
    ):
        return "CLASSIFICATION_MISMATCH"

    return "EVIDENCE_MISMATCH"


    return "EVIDENCE_MISMATCH"

