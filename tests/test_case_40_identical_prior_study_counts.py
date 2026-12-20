import pytest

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


@pytest.mark.parametrize(
    "context, expected_result",
    [
        pytest.param(
            "In a previous study, "
            "100 participants were randomized.",
            True,
            id="previous_study"
        ),
        pytest.param(
            "In a prior study, "
            "100 participants were randomized.",
            True,
            id="prior_study"
        ),
        pytest.param(
            "In an earlier study, "
            "100 participants were randomized.",
            True,
            id="earlier_study"
        ),
        pytest.param(
            "In a previous clinical trial, "
            "100 participants were randomized.",
            True,
            id="previous_clinical_trial"
        ),
        pytest.param(
            "In the current study, "
            "100 participants were randomized.",
            False,
            id="current_study"
        ),
        pytest.param(
            "In the present study, "
            "100 participants were randomized.",
            False,
            id="present_study"
        ),
        pytest.param(
            "In this study, "
            "100 participants were randomized.",
            False,
            id="this_study"
        ),
        pytest.param(
            "A total of 100 participants "
            "were randomized.",
            False,
            id="no_study_indicator"
        )
    ]
)
def test_prior_study_terminology(
    context,
    expected_result
):

    finding = {
        "section": "methods",
        "numeric_value": 100,
        "context": context,
        "match_start": context.index("100")
    }

    result = is_prior_study_finding(finding)

    assert result is expected_result



@pytest.mark.parametrize(
    "context, numeric_value, occurrence, expected_result",
    [
        pytest.param(
            "In a previous study, "
            "100 participants were screened whereas "
            "in the current study, "
            "100 participants were randomized.",
            100,
            "first",
            True,
            id="identical_counts_prior_first"
        ),
        pytest.param(
            "In a previous study, "
            "100 participants were screened whereas "
            "in the current study, "
            "100 participants were randomized.",
            100,
            "last",
            False,
            id="identical_counts_current_last"
        ),
        pytest.param(
            "In the current study, "
            "100 participants were randomized whereas "
            "in a previous study, "
            "100 participants were screened.",
            100,
            "first",
            False,
            id="reversed_current_first"
        ),
        pytest.param(
            "In the current study, "
            "100 participants were randomized whereas "
            "in a previous study, "
            "100 participants were screened.",
            100,
            "last",
            True,
            id="reversed_prior_last"
        ),
        pytest.param(
            "In a previous study, "
            "1,500 participants were screened whereas "
            "in the current study, "
            "1,500 participants were randomized.",
            1500,
            "first",
            True,
            id="formatted_prior_count"
        ),
        pytest.param(
            "In a previous study, "
            "1,500 participants were screened whereas "
            "in the current study, "
            "1,500 participants were randomized.",
            1500,
            "last",
            False,
            id="formatted_current_count"
        ),
        pytest.param(
            "In a previous study, "
            "150 participants were screened whereas "
            "in the current study, "
            "100 participants were randomized.",
            150,
            None,
            True,
            id="unique_prior_count_without_position"
        ),
        pytest.param(
            "In a previous study, "
            "150 participants were screened whereas "
            "in the current study, "
            "100 participants were randomized.",
            100,
            None,
            False,
            id="unique_current_count_without_position"
        ),
        pytest.param(
            "In a previous study, "
            "100 participants were screened whereas "
            "in the current study, "
            "100 participants were randomized.",
            100,
            None,
            False,
            id="ambiguous_count_without_position"
        )
    ]
)
def test_prior_study_positional_boundaries(
    context,
    numeric_value,
    occurrence,
    expected_result
):

    finding = {
        "section": "methods",
        "numeric_value": numeric_value,
        "context": context
    }

    expression = f"{numeric_value:,}"

    if occurrence == "first":

        finding["match_start"] = (
            context.index(expression)
        )

    elif occurrence == "last":

        finding["match_start"] = (
            context.rindex(expression)
        )

    result = is_prior_study_finding(finding)

    assert result is expected_result

