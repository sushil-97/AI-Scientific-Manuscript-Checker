import pytest

from evaluation.metrics import normalize_classification


@pytest.mark.parametrize(
    "classification, expected_result",
    [
        ("POTENTIAL_DISCREPANCY", "POSITIVE"),
        ("CONSISTENT", "NEGATIVE"),
        ("INFORMATIONAL_ONLY", "NEGATIVE"),
        ("NOT_EVALUATED", "ABSTENTION"),
    ]
)
def test_normalize_valid_classification(
    classification,
    expected_result
):

    result = normalize_classification(
        classification
    )

    assert result == expected_result


@pytest.mark.parametrize(
    "classification",
    [
        "UNKNOWN",
        "",
        None,
        "EVIDENCE_MISMATCH",
    ]
)
def test_normalize_invalid_classification(
    classification
):

    with pytest.raises(
        ValueError,
        match="Unsupported classification"
    ):

        normalize_classification(
            classification
        )
