from manuscript_checker import extract_sample_sizes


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
