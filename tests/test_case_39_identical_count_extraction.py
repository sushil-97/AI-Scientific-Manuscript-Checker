from manuscript_checker import (
    extract_sample_sizes,
    add_sample_size_roles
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

