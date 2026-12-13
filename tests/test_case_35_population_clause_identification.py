import pytest

from manuscript_checker import get_population_clause


@pytest.mark.parametrize(
    "context, numeric_value, expected_clause",
    [
        pytest.param(
            "150 participants were screened for eligibility.",
            150,
            "150 participants were screened for eligibility.",
            id="no_contrast_separator"
        ),

        pytest.param(
            "150 participants were screened whereas "
            "100 participants were randomized.",
            150,
            "150 participants were screened",
            id="whereas_first_clause"
        ),

        pytest.param(
            "150 participants were screened whereas "
            "100 participants were randomized.",
            100,
            "100 participants were randomized.",
            id="whereas_second_clause"
        ),

        pytest.param(
            "150 participants were screened while "
            "100 participants were randomized.",
            150,
            "150 participants were screened",
            id="while_first_clause"
        ),

        pytest.param(
            "150 participants were screened while "
            "100 participants were randomized.",
            100,
            "100 participants were randomized.",
            id="while_second_clause"
        ),

        pytest.param(
            "150 participants were screened; however, "
            "100 participants were randomized.",
            150,
            "150 participants were screened;",
            id="however_first_clause"
        ),

        pytest.param(
            "150 participants were screened; however, "
            "100 participants were randomized.",
            100,
            ", 100 participants were randomized.",
            id="however_second_clause"
        ),

        pytest.param(
            "150 participants were screened WHEREAS "
            "100 participants were randomized.",
            100,
            "100 participants were randomized.",
            id="case_insensitive_separator"
        )
    ]
)
def test_population_clause_identification(
    context,
    numeric_value,
    expected_clause
):

    finding = {
        "context": context,
        "numeric_value": numeric_value
    }

    result = get_population_clause(finding)

    assert result == expected_clause



@pytest.mark.parametrize(
    "context, numeric_value, occurrence, expected_clause",
    [
        pytest.param(
            "150 participants were screened whereas "
            "100 participants were randomized.",
            150,
            "first",
            "150 participants were screened",
            id="position_first_clause"
        ),

        pytest.param(
            "150 participants were screened whereas "
            "100 participants were randomized.",
            100,
            "first",
            "100 participants were randomized.",
            id="position_second_clause"
        ),

        pytest.param(
            "100 participants were screened whereas "
            "100 participants were randomized.",
            100,
            "first",
            "100 participants were screened",
            id="identical_counts_first_occurrence"
        ),

        pytest.param(
            "100 participants were screened whereas "
            "100 participants were randomized.",
            100,
            "last",
            "100 participants were randomized.",
            id="identical_counts_last_occurrence"
        ),

        pytest.param(
            "In an independent feasibility study, "
            "100 participants were screened whereas "
            "in the main study, "
            "100 participants were randomized.",
            100,
            "first",
            "in an independent feasibility study, "
            "100 participants were screened",
            id="independent_population_position"
        ),

        pytest.param(
            "In an independent feasibility study, "
            "100 participants were screened whereas "
            "in the main study, "
            "100 participants were randomized.",
            100,
            "last",
            "in the main study, "
            "100 participants were randomized.",
            id="main_population_position"
        )
    ]
)
def test_population_clause_positional_metadata(
    context,
    numeric_value,
    occurrence,
    expected_clause
):

    if occurrence == "first":

        match_start = context.index(
            str(numeric_value)
        )

    else:

        match_start = context.rindex(
            str(numeric_value)
        )

    finding = {
        "context": context,
        "numeric_value": numeric_value,
        "match_start": match_start
    }

    result = get_population_clause(finding)

    assert result == expected_clause

