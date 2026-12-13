import pytest

from manuscript_checker import (
    detect_screening_to_randomization_flow
)


@pytest.mark.parametrize(
    "screened_context, randomized_context, "
    "screened_count, randomized_count, "
    "expected_interpretation",
    [
        pytest.param(
            "In an independent feasibility study, "
            "150 participants were screened.",
            "In the main study, "
            "100 participants were randomized.",
            150,
            100,
            None,
            id="independent_feasibility_vs_main"
        ),

        pytest.param(
            "In a separate pilot study, "
            "150 participants were screened.",
            "In the main study, "
            "100 participants were randomized.",
            150,
            100,
            None,
            id="separate_pilot_vs_main"
        ),

        pytest.param(
            "In the main study, "
            "150 participants were screened.",
            "In an independent cohort, "
            "100 participants were randomized.",
            150,
            100,
            None,
            id="reversed_population_conflict"
        ),

        pytest.param(
            "In the main study, "
            "150 participants were screened.",
            "In the main study, "
            "100 participants were randomized.",
            150,
            100,
            "INFORMATIONAL_ONLY",
            id="same_main_study"
        ),

        pytest.param(
            "In the feasibility study, "
            "150 participants were screened.",
            "In the feasibility study, "
            "100 participants were randomized.",
            150,
            100,
            "INFORMATIONAL_ONLY",
            id="same_feasibility_study"
        ),

        pytest.param(
            "In an independent feasibility study, "
            "150 participants were screened.",
            "In the independent feasibility study, "
            "100 participants were randomized.",
            150,
            100,
            "INFORMATIONAL_ONLY",
            id="same_independent_study"
        ),

        pytest.param(
            "150 participants were screened.",
            "100 participants were randomized.",
            150,
            100,
            "INFORMATIONAL_ONLY",
            id="no_explicit_population_conflict"
        ),

        pytest.param(
            "In the main study, "
            "100 participants were screened.",
            "In the main study, "
            "150 participants were randomized.",
            100,
            150,
            "POTENTIAL_DISCREPANCY",
            id="valid_population_numerical_discrepancy"
        )
    ]
)
def test_screening_flow_population_context(
    screened_context,
    randomized_context,
    screened_count,
    randomized_count,
    expected_interpretation
):

    findings = [
        {
            "section": "methods",
            "role": "SCREENED",
            "numeric_value": screened_count,
            "context": screened_context
        },
        {
            "section": "methods",
            "role": "RANDOMIZED",
            "numeric_value": randomized_count,
            "context": randomized_context
        }
    ]

    result = detect_screening_to_randomization_flow(
        findings
    )

    if expected_interpretation is None:

        assert result is None

    else:

        assert result is not None

        assert result["screened"] == screened_count

        assert result["randomized"] == randomized_count

        assert result["difference"] == (
            screened_count - randomized_count
        )

        assert (
            result["interpretation"]
            == expected_interpretation
        )
