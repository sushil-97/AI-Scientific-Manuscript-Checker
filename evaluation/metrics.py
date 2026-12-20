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

def calculate_performance_metrics(confusion_matrix):
    tp = confusion_matrix["TP"]
    tn = confusion_matrix["TN"]
    fp = confusion_matrix["FP"]
    fn = confusion_matrix["FN"]

    precision = (
        tp / (tp + fp)
        if (tp + fp) > 0
        else 0.0
    )

    recall = (
        tp / (tp + fn)
        if (tp + fn) > 0
        else 0.0
    )

    f1_score = (
        2 * precision * recall / (precision + recall)
        if (precision + recall) > 0
        else 0.0
    )

    accuracy = (
        (tp + tn) / (tp + tn + fp + fn)
        if (tp + tn + fp + fn) > 0
        else 0.0
    )

    return {
        "precision": precision,
        "recall": recall,
        "f1_score": f1_score,
        "accuracy": accuracy,
    }

def calculate_coverage_metrics(confusion_matrix):
    tp = confusion_matrix["TP"]
    tn = confusion_matrix["TN"]
    fp = confusion_matrix["FP"]
    fn = confusion_matrix["FN"]
    abstention = confusion_matrix["ABSTENTION"]

    evaluated = tp + tn + fp + fn
    total = evaluated + abstention

    coverage = (
        evaluated / total
        if total > 0
        else 0.0
    )

    abstention_rate = (
        abstention / total
        if total > 0
        else 0.0
    )

    return {
        "total_cases": total,
        "evaluated_cases": evaluated,
        "abstained_cases": abstention,
        "coverage": coverage,
        "abstention_rate": abstention_rate,
    }

def calculate_evaluation_metrics(expected, predicted):
    confusion_matrix = calculate_confusion_matrix(
        expected,
        predicted
    )

    performance = calculate_performance_metrics(
        confusion_matrix
    )

    coverage = calculate_coverage_metrics(
        confusion_matrix
    )

    abstention = calculate_abstention_metrics(
        expected,
        predicted
    )

    return {
        "confusion_matrix": confusion_matrix,
        "performance": performance,
        "coverage": coverage,
        "abstention": abstention
    }
    
def calculate_abstention_metrics(expected, predicted):
    if len(expected) != len(predicted):
        raise ValueError(
            "Expected and predicted classifications must have equal lengths"
        )

    abstention_metrics = {
        "correct_abstentions": 0,
        "missed_positive_evaluations": 0,
        "missed_negative_evaluations": 0,
        "unexpected_evaluations": 0
    }

    for expected_label, predicted_label in zip(expected, predicted):
        expected_normalized = normalize_classification(expected_label)
        predicted_normalized = normalize_classification(predicted_label)

        if expected_normalized == "ABSTENTION":
            if predicted_normalized == "ABSTENTION":
                abstention_metrics["correct_abstentions"] += 1
            else:
                abstention_metrics["unexpected_evaluations"] += 1

        elif predicted_normalized == "ABSTENTION":
            if expected_normalized == "POSITIVE":
                abstention_metrics["missed_positive_evaluations"] += 1

            elif expected_normalized == "NEGATIVE":
                abstention_metrics["missed_negative_evaluations"] += 1

    return abstention_metrics
