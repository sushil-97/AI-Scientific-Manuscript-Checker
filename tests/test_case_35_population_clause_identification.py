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





@pytest.mark.parametrize(
    "context, numeric_value, expected_clause",
    [
        pytest.param(
            "100 participants were screened whereas "
            "100 participants were randomized.",
            100,
            "100 participants were screened whereas "
            "100 participants were randomized.",
            id="ambiguous_two_clauses"
        ),

        pytest.param(
            "100 participants were screened whereas "
            "100 participants were randomized while "
            "100 participants were analyzed.",
            100,
            "100 participants were screened whereas "
            "100 participants were randomized while "
            "100 participants were analyzed.",
            id="ambiguous_three_clauses"
        ),

        pytest.param(
            "150 participants were screened whereas "
            "100 participants were randomized.",
            200,
            "150 participants were screened whereas "
            "100 participants were randomized.",
            id="numeric_value_not_found"
        ),

        pytest.param(
            "150 participants were screened from "
            "150 eligible volunteers whereas "
            "100 participants were randomized.",
            150,
            "150 participants were screened from "
            "150 eligible volunteers",
            id="repeated_count_within_one_clause"
        ),

        pytest.param(
            "In an independent feasibility study, "
            "100 participants were screened whereas "
            "in the main study, "
            "100 participants were randomized.",
            100,
            "in an independent feasibility study, "
            "100 participants were screened whereas "
            "in the main study, "
            "100 participants were randomized.",
            id="ambiguous_population_attribution"
        ),

        pytest.param(
            "150 participants were screened whereas "
            "120 participants were eligible while "
            "100 participants were randomized.",
            120,
            "120 participants were eligible",
            id="unique_count_across_three_clauses"
        )
    ]
)
def test_population_clause_ambiguous_fallback(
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
    "match_start",
    [
        pytest.param(
            -1,
            id="negative_position"
        ),

        pytest.param(
            999,
            id="position_outside_context"
        ),

        pytest.param(
            None,
            id="null_position"
        ),

        pytest.param(
            "0",
            id="string_position"
        ),

        pytest.param(
            10.5,
            id="floating_point_position"
        ),

        pytest.param(
            31,
            id="position_inside_separator"
        )
    ]
)

def test_population_clause_invalid_position(
    match_start
):

    context = (
        "150 participants were screened whereas "
        "100 participants were randomized."
    )

    finding = {
        "context": context,
        "numeric_value": 100,
        "match_start": match_start
    }

    result = get_population_clause(finding)

    assert result == (
        "100 participants were randomized."
    )



@pytest.mark.parametrize(
    "numeric_value, position_value, expected_clause",
    [
        pytest.param(
            100,
            150,
            "100 participants were randomized.",
            id="incorrect_position_first_clause"
        ),

        pytest.param(
            150,
            100,
            "150 participants were screened",
            id="incorrect_position_second_clause"
        )
    ]
)
def test_population_clause_position_value_consistency(
    numeric_value,
    position_value,
    expected_clause
):

    context = (
        "150 participants were screened whereas "
        "100 participants were randomized."
    )

    match_start = context.index(
        str(position_value)
    )

    finding = {
        "context": context,
        "numeric_value": numeric_value,
        "match_start": match_start
    }

    result = get_population_clause(finding)

    assert result == expected_clause




@pytest.mark.parametrize(
    "context, numeric_value, match_start, expected_clause",
    [
        pytest.param(
            "100 participants were screened whereas "
            "100 participants were randomized.",
            100,
            False,
            "100 participants were screened whereas "
            "100 participants were randomized.",
            id="boolean_false_position"
        ),

        pytest.param(
            " 100 participants were screened whereas "
            "100 participants were randomized.",
            100,
            True,
            " 100 participants were screened whereas "
            "100 participants were randomized.",
            id="boolean_true_position"
        ),

        pytest.param(
            "150 participants were screened whereas "
            "150 participants were randomized.",
            150,
            1,
            "150 participants were screened whereas "
            "150 participants were randomized.",
            id="position_inside_number_second_digit"
        ),

        pytest.param(
            "150 participants were screened whereas "
            "150 participants were randomized.",
            150,
            2,
            "150 participants were screened whereas "
            "150 participants were randomized.",
            id="position_inside_number_third_digit"
        ),

        pytest.param(
            "150 participants were screened whereas "
            "150 participants were randomized.",
            150,
            3,
            "150 participants were screened whereas "
            "150 participants were randomized.",
            id="position_points_to_whitespace"
        ),

        pytest.param(
            "150 participants were screened whereas "
            "150 participants were randomized.",
            150,
            4,
            "150 participants were screened whereas "
            "150 participants were randomized.",
            id="position_points_to_letter"
        )
    ]
)
def test_population_clause_position_boundaries(
    context,
    numeric_value,
    match_start,
    expected_clause
):

    finding = {
        "context": context,
        "numeric_value": numeric_value,
        "match_start": match_start
    }

    result = get_population_clause(finding)

    assert result == expected_clause



@pytest.mark.parametrize(
    "context, numeric_value, position_expression, "
    "occurrence, expected_clause",
    [
        pytest.param(
            "1,500 participants were screened whereas "
            "1,000 participants were randomized.",
            1500,
            None,
            None,
            "1,500 participants were screened",
            id="formatted_screened_count"
        ),

        pytest.param(
            "1,500 participants were screened whereas "
            "1,000 participants were randomized.",
            1000,
            None,
            None,
            "1,000 participants were randomized.",
            id="formatted_randomized_count"
        ),

        pytest.param(
            "100,000 participants were screened whereas "
            "10,000 participants were randomized.",
            100000,
            None,
            None,
            "100,000 participants were screened",
            id="six_digit_participant_count"
        ),

        pytest.param(
            "1,000,000 participants were screened whereas "
            "100,000 participants were randomized.",
            1000000,
            None,
            None,
            "1,000,000 participants were screened",
            id="million_participant_count"
        ),

        pytest.param(
            "1,500 participants were screened whereas "
            "1,500 participants were randomized.",
            1500,
            "1,500",
            "last",
            "1,500 participants were randomized.",
            id="identical_formatted_counts_with_position"
        ),

        pytest.param(
            "1,500 participants were screened whereas "
            "1,500 participants were randomized.",
            1500,
            None,
            None,
            "1,500 participants were screened whereas "
            "1,500 participants were randomized.",
            id="identical_formatted_counts_without_position"
        ),

        pytest.param(
            "1,500 participants were screened whereas "
            "1,500 participants were randomized.",
            1500,
            ",",
            "first",
            "1,500 participants were screened whereas "
            "1,500 participants were randomized.",
            id="position_points_to_comma"
        ),

        pytest.param(
            "1,500 participants were screened whereas "
            "1,000 participants were randomized.",
            1000,
            "1,500",
            "first",
            "1,000 participants were randomized.",
            id="incorrect_formatted_number_position"
        )
    ]
)
def test_population_clause_formatted_numbers(
    context,
    numeric_value,
    position_expression,
    occurrence,
    expected_clause
):

    finding = {
        "context": context,
        "numeric_value": numeric_value
    }

    if position_expression is not None:

        if occurrence == "last":

            match_start = context.rindex(
                position_expression
            )

        else:

            match_start = context.index(
                position_expression
            )

        finding["match_start"] = match_start

    result = get_population_clause(finding)

    assert result == expected_clause

