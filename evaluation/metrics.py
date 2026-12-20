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
