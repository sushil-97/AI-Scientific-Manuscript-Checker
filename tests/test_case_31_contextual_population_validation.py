import pytest

from manuscript_checker import (
    has_conflicting_population_context
)


@pytest.mark.parametrize(
    "screened_context, randomized_context, expected_conflict",
    [
        pytest.param(
            "In an independent feasibility study, "
            "150 participants were screened.",
            "In the main study, "
            "100 participants were randomized.",
            True,
            id="independent_feasibility_vs_main"
        ),

        pytest.param(
            "In a separate pilot study, "
            "150 participants were screened.",
            "In the main study, "
            "100 participants were randomized.",
            True,
            id="separate_pilot_vs_main"
        ),

        pytest.param(
            "In an independent cohort, "
            "150 participants were screened.",
            "In the current study, "
            "100 participants were randomized.",
            True,
            id="independent_cohort_vs_current"
        ),

        pytest.param(
            "In the main study, "
            "150 participants were screened.",
            "In an independent feasibility study, "
            "100 participants were randomized.",
            True,
            id="reversed_population_relationship"
        ),

        pytest.param(
            "In an unrelated trial, "
            "150 participants were screened.",
            "In the primary trial, "
            "100 participants were randomized.",
            True,
            id="unrelated_trial_vs_primary"
        ),

        pytest.param(
            "In the main study, "
            "150 participants were screened.",
            "In the main study, "
            "100 participants were randomized.",
            False,
            id="same_main_study"
        ),

        pytest.param(
            "In the feasibility study, "
            "150 participants were screened.",
            "In the feasibility study, "
            "100 participants were randomized.",
            False,
            id="same_feasibility_study"
        ),

        pytest.param(
            "In an independent feasibility study, "
            "150 participants were screened.",
            "In the independent feasibility study, "
            "100 participants were randomized.",
            False,
            id="same_independent_study"
        ),

        pytest.param(
            "150 participants were screened.",
            "100 participants were randomized.",
            False,
            id="no_contextual_indicators"
        ),

        pytest.param(
            "In the pilot study, "
            "150 participants were screened.",
            "In the main study, "
            "100 participants were randomized.",
            False,
            id="pilot_without_explicit_independence"
        )
    ]
)
def test_conflicting_population_context(
    screened_context,
    randomized_context,
    expected_conflict
):

    screened_finding = {
        "section": "methods",
        "role": "SCREENED",
        "numeric_value": 150,
        "context": screened_context
    }

    randomized_finding = {
        "section": "methods",
        "role": "RANDOMIZED",
        "numeric_value": 100,
        "context": randomized_context
    }

    result = has_conflicting_population_context(
        screened_finding,
        randomized_finding
    )

    assert result == expected_conflict
