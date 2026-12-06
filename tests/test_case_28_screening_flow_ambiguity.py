
import pytest

from manuscript_checker import (
    detect_screening_to_randomization_flow
)


@pytest.mark.parametrize(
    "screened_counts, randomized_counts, expected_valid",
    [
        pytest.param(
            [150], [100], True,
            id="unambiguous_counts"
        ),
        pytest.param(
            [150, 200], [100], False,
            id="ambiguous_screened_counts"
        ),
        pytest.param(
            [150], [100, 120], False,
            id="ambiguous_randomized_counts"
        ),
        pytest.param(
            [150, 200], [100, 120], False,
            id="both_roles_ambiguous"
        )
    ]
)
def test_screening_flow_ambiguity(
    screened_counts,
    randomized_counts,
    expected_valid
):

    findings = []

    for count in screened_counts:
        findings.append({
            "section": "methods",
            "role": "SCREENED",
            "numeric_value": count,
            "context": (
                f"{count} participants were screened."
            )
        })

    for count in randomized_counts:
        findings.append({
            "section": "methods",
            "role": "RANDOMIZED",
            "numeric_value": count,
            "context": (
                f"{count} participants were randomized."
            )
        })

    result = detect_screening_to_randomization_flow(
        findings
    )

    if expected_valid:

        assert result is not None
        assert result["screened"] == 150
        assert result["randomized"] == 100
        assert result["difference"] == 50
        assert (
            result["interpretation"]
            == "INFORMATIONAL_ONLY"
        )

    else:

        assert result is None
