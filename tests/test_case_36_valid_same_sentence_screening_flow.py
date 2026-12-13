import pytest

from manuscript_checker import (
    detect_screening_to_randomization_flow
)


@pytest.mark.parametrize(
    "context, screened, randomized, expected_result",
    [
        pytest.param(
            "In the main study, 150 participants "
            "were screened whereas in the main study, "
            "100 participants were randomized.",
            150,
            100,
            "INFORMATIONAL_ONLY",
            id="same_main_study_population"
        ),

        pytest.param(
            "In the feasibility study, 120 participants "
            "were screened while in the feasibility study, "
            "80 participants were randomized.",
            120,
            80,
            "INFORMATIONAL_ONLY",
            id="same_feasibility_population"
        ),

        pytest.param(
            "In an independent feasibility study, "
            "150 participants were screened whereas "
            "in the same independent feasibility study, "
            "100 participants were randomized.",
            150,
            100,
            "INFORMATIONAL_ONLY",
            id="same_independent_population"
        ),

        pytest.param(
            "150 participants were screened whereas "
            "100 participants were randomized.",
            150,
            100,
            "INFORMATIONAL_ONLY",
            id="no_explicit_population_label"
        ),

        pytest.param(
            "In the main study, 100 participants "
            "were screened whereas in the main study, "
            "100 participants were randomized.",
            100,
            100,
            "INFORMATIONAL_ONLY",
            id="equal_participant_counts"
        ),

        pytest.param(
            "In the main study, 100 participants "
            "were screened whereas in the main study, "
            "150 participants were randomized.",
            100,
            150,
            "POTENTIAL_DISCREPANCY",
            id="randomized_exceeds_screened"
        )
    ]
)
def test_valid_same_sentence_screening_flow(
    context,
    screened,
    randomized,
    expected_result
):

    findings = [
        {
            "section": "methods",
            "role": "SCREENED",
            "numeric_value": screened,
            "context": context,
            "match_start": context.index(
                str(screened)
            )
        },
        {
            "section": "methods",
            "role": "RANDOMIZED",
            "numeric_value": randomized,
            "context": context,
            "match_start": context.rindex(
                str(randomized)
            )
        }
    ]

    result = detect_screening_to_randomization_flow(
        findings
    )

    assert result is not None

    assert result["screened"] == screened

    assert result["randomized"] == randomized

    assert result["difference"] == (
        screened - randomized
    )

    assert result["interpretation"] == expected_result

    assert result["evidence"]["section"] == "methods"

    assert result["evidence"]["text"] == context
