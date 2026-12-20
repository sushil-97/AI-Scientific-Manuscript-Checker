"""
Performance metrics for scientific manuscript
discrepancy detection.
"""


POSITIVE_CLASSIFICATIONS = {
    "POTENTIAL_DISCREPANCY"
}


NEGATIVE_CLASSIFICATIONS = {
    "CONSISTENT",
    "INFORMATIONAL_ONLY"
}


ABSTENTION_CLASSIFICATIONS = {
    "NOT_EVALUATED"
}


def normalize_classification(classification):
    """
    Convert a detector classification into a
    standardized evaluation category.

    Returns:
        POSITIVE
        NEGATIVE
        ABSTENTION

    Raises:
        ValueError for unsupported classifications.
    """

    if classification in POSITIVE_CLASSIFICATIONS:
        return "POSITIVE"

    if classification in NEGATIVE_CLASSIFICATIONS:
        return "NEGATIVE"

    if classification in ABSTENTION_CLASSIFICATIONS:
        return "ABSTENTION"

    raise ValueError(
        f"Unsupported classification: {classification}"
    )

def calculate_confusion_matrix(expected, predicted):
    if len(expected) != len(predicted):
        raise ValueError(
            "Expected and predicted lengths must match"
        )

    counts = {
        "TP": 0,
        "TN": 0,
        "FP": 0,
        "FN": 0,
        "ABSTENTION": 0,
    }

    for expected_value, predicted_value in zip(
        expected, predicted
    ):
        actual = normalize_classification(expected_value)
        prediction = normalize_classification(predicted_value)

        if actual == "ABSTENTION" or prediction == "ABSTENTION":
            counts["ABSTENTION"] += 1

        elif actual == "POSITIVE":
            if prediction == "POSITIVE":
                counts["TP"] += 1
            else:
                counts["FN"] += 1

        elif actual == "NEGATIVE":
            if prediction == "NEGATIVE":
                counts["TN"] += 1
            else:
                counts["FP"] += 1

    return counts
