import pytest

from manuscript_checker import (
    detect_screening_to_randomization_flow
)


@pytest.mark.parametrize(
    "context, screened, randomized",
    [
        pytest.param(
            "In an independent feasibility study, "
            "150 participants were screened whereas "
            "in the main study, "
            "100 participants were randomized.",
            150,
            100,
            id="independent_feasibility_vs_main"
        ),

        pytest.param(
            "In a separate pilot study, "
            "120 participants were screened while "
            "in the primary study, "
            "80 participants were randomized.",
            120,
            80,
            id="separate_pilot_vs_primary"
        ),

        pytest.param(
            "In an independent cohort, "
            "200 participants were screened; however, "
            "in the current study, "
            "150 participants were randomized.",
            200,
            150,
            id="independent_cohort_vs_current"
        ),

        pytest.param(
            "In the main study, "
            "150 participants were screened whereas "
            "in an independent cohort, "
            "100 participants were randomized.",
            150,
            100,
            id="main_vs_independent_cohort"
        ),

        pytest.param(
            "In an unrelated trial, "
            "100 participants were screened while "
            "in the present study, "
            "150 participants were randomized.",
            100,
            150,
            id="unrelated_trial_vs_present"
        ),

        pytest.param(
            "In an independent feasibility study, "
            "100 participants were screened whereas "
            "in the main study, "
            "100 participants were randomized.",
            100,
            100,
            id="unrelated_identical_counts"
        ),

        pytest.param(
            "In an independent cohort, "
            "1,500 participants were screened whereas "
            "in the main study, "
            "1,000 participants were randomized.",
            1500,
            1000,
            id="unrelated_formatted_counts"
        ),

        pytest.param(
            "In an independent cohort, "
            "1,500 participants were screened whereas "
            "in the main study, "
            "1,500 participants were randomized.",
            1500,
            1500,
            id="unrelated_identical_formatted_counts"
        )
    ]
)
def test_invalid_same_sentence_screening_flow(
    context,
    screened,
    randomized
):

    screened_expression = f"{screened:,}"

    randomized_expression = f"{randomized:,}"

    findings = [
        {
            "section": "methods",
            "role": "SCREENED",
            "numeric_value": screened,
            "context": context,
            "match_start": context.index(
                screened_expression
            )
        },
        {
            "section": "methods",
            "role": "RANDOMIZED",
            "numeric_value": randomized,
            "context": context,
            "match_start": context.rindex(
                randomized_expression
            )
        }
    ]

    result = detect_screening_to_randomization_flow(
        findings
    )

    assert result is None
