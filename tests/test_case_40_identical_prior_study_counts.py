from manuscript_checker import (
    extract_sample_sizes,
    add_sample_size_roles,
    remove_duplicate_sample_sizes,
    is_prior_study_finding
)


def test_identical_prior_and_current_study_counts():

    context = (
        "In a previous study, "
        "100 participants were screened for eligibility, "
        "whereas in the current study, "
        "100 participants were randomized into "
        "intervention and control groups."
    )

    sections = {
        "methods": context
    }

    findings = extract_sample_sizes(sections)

    findings = add_sample_size_roles(findings)

    findings = remove_duplicate_sample_sizes(
        findings
    )

    assert len(findings) == 2

    findings = sorted(
        findings,
        key=lambda finding: finding["match_start"]
    )

    prior_finding = findings[0]

    current_finding = findings[1]

    assert prior_finding["numeric_value"] == 100

    assert current_finding["numeric_value"] == 100

    assert prior_finding["role"] == "SCREENED"

    assert current_finding["role"] == "RANDOMIZED"

    assert is_prior_study_finding(
        prior_finding
    ) is True

    assert is_prior_study_finding(
        current_finding
    ) is False
