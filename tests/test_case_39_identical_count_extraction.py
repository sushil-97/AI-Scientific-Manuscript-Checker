from manuscript_checker import (
    extract_sample_sizes,
    add_sample_size_roles,
    remove_duplicate_sample_sizes
)


def test_extract_identical_participant_counts():

    context = (
        "In an independent feasibility study, "
        "100 participants were screened for eligibility, "
        "whereas in the main study, "
        "100 participants were randomized into "
        "intervention and control groups."
    )

    sections = {
        "methods": context
    }

    findings = extract_sample_sizes(sections)

    assert len(findings) == 2

    findings = sorted(
        findings,
        key=lambda finding: finding["match_start"]
    )

    first_finding = findings[0]

    second_finding = findings[1]

    assert first_finding["numeric_value"] == 100

    assert second_finding["numeric_value"] == 100

    assert first_finding["expression"] == (
        "100 participants"
    )

    assert second_finding["expression"] == (
        "100 participants"
    )

    assert first_finding["section"] == "methods"

    assert second_finding["section"] == "methods"

    assert first_finding["context"] == context

    assert second_finding["context"] == context



def test_classify_identical_participant_count_roles():

    context = (
        "In an independent feasibility study, "
        "100 participants were screened for eligibility, "
        "whereas in the main study, "
        "100 participants were randomized into "
        "intervention and control groups."
    )

    sections = {
        "methods": context
    }

    findings = extract_sample_sizes(sections)

    enriched_findings = add_sample_size_roles(
        findings
    )

    assert len(enriched_findings) == 2

    enriched_findings = sorted(
        enriched_findings,
        key=lambda finding: finding["match_start"]
    )

    first_finding = enriched_findings[0]

    second_finding = enriched_findings[1]

    assert first_finding["numeric_value"] == 100

    assert second_finding["numeric_value"] == 100

    assert first_finding["role"] == "SCREENED"

    assert second_finding["role"] == "RANDOMIZED"



def test_identical_count_extraction_positions():

    context = (
        "In an independent feasibility study, "
        "100 participants were screened for eligibility, "
        "whereas in the main study, "
        "100 participants were randomized into "
        "intervention and control groups."
    )

    sections = {
        "methods": context
    }

    findings = extract_sample_sizes(sections)

    assert len(findings) == 2

    findings = sorted(
        findings,
        key=lambda finding: finding["match_start"]
    )

    first_finding = findings[0]

    second_finding = findings[1]

    expected_first_position = context.index("100")

    expected_second_position = context.rindex("100")

    assert first_finding["match_start"] == (
        expected_first_position
    )

    assert second_finding["match_start"] == (
        expected_second_position
    )

    assert first_finding["expression_start"] == (
        expected_first_position
    )

    assert second_finding["expression_start"] == (
        expected_second_position
    )

    assert (
        first_finding["match_start"]
        != second_finding["match_start"]
    )

    for finding in findings:

        start = finding["match_start"]

        assert context[start:start + 3] == "100"

        expression_start = finding["expression_start"]

        expression = finding["expression"]

        assert context[
            expression_start:
            expression_start + len(expression)
        ] == expression



def test_deduplicate_identical_participant_counts():

    context = (
        "In an independent feasibility study, "
        "100 participants were screened for eligibility, "
        "whereas in the main study, "
        "100 participants were randomized into "
        "intervention and control groups."
    )

    sections = {
        "methods": context
    }

    findings = extract_sample_sizes(sections)

    enriched_findings = add_sample_size_roles(
        findings
    )

    assert len(enriched_findings) == 2

    # Preserve distinct participant occurrences.
    unique_findings = remove_duplicate_sample_sizes(
        enriched_findings
    )

    assert len(unique_findings) == 2

    # Introduce genuine duplicate findings.
    duplicated_findings = (
        enriched_findings
        + [
            enriched_findings[0].copy(),
            enriched_findings[1].copy()
        ]
    )

    assert len(duplicated_findings) == 4

    deduplicated_findings = (
        remove_duplicate_sample_sizes(
            duplicated_findings
        )
    )

    assert len(deduplicated_findings) == 2

    deduplicated_findings = sorted(
        deduplicated_findings,
        key=lambda finding: finding["match_start"]
    )

    assert deduplicated_findings[0]["role"] == (
        "SCREENED"
    )

    assert deduplicated_findings[1]["role"] == (
        "RANDOMIZED"
    )

    assert (
        deduplicated_findings[0]["match_start"]
        != deduplicated_findings[1]["match_start"]
    )

    assert all(
        finding["numeric_value"] == 100
        for finding in deduplicated_findings
    )
