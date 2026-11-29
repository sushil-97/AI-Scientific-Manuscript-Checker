def validate_randomized_evidence(
    comparisons,
    expected_sections,
    expected_result,
    strict=False
):
    if not expected_sections:
        return False

    return any(
        comparison.get("role") == "RANDOMIZED"
        and all(
            comparison["sections"].get(section) == counts
            for section, counts in expected_sections.items()
        )
        and (
            not strict
            or set(comparison["sections"]) == set(expected_sections)
        )
        and comparison["result"] == expected_result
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

