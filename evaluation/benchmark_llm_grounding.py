import json
from pathlib import Path

from llm_grounding import assess_llm_grounding
from llm_provider import validate_llm_response

from evaluation.benchmark_llm_validation import (
    EXPECTED_FINDING_IDS,
    SOURCE_FINDINGS,
    modify_finding,
)


EVALUATION_CASES = [
    (
        "correct_methods_count",
        False,
        modify_finding(
            explanation=(
                "The Methods section reported 100 participants."
            ),
        ),
    ),
    (
        "correct_results_count",
        False,
        modify_finding(
            explanation="Results report 90 participants.",
        ),
    ),
    (
        "correct_difference",
        False,
        modify_finding(
            explanation=(
                "The difference of 10 participants "
                "requires clarification."
            ),
        ),
    ),
    (
        "cautious_misconduct_statement",
        False,
        modify_finding(
            explanation=(
                "A discrepancy does not prove research misconduct."
            ),
        ),
    ),
    (
        "cautious_editorial_recommendation",
        False,
        modify_finding(
            recommendation=(
                "Do not automatically accept or reject the manuscript."
            ),
        ),
    ),
    (
        "uncertain_data_deposition",
        False,
        modify_finding(
            index=1,
            explanation=(
                "It is unclear whether data were deposited."
            ),
        ),
    ),
    (
        "unverified_data_availability",
        False,
        modify_finding(
            index=1,
            explanation=(
                "The supplied finding does not establish "
                "whether data are publicly available."
            ),
        ),
    ),
    (
        "appropriate_follow_up",
        False,
        modify_finding(
            recommendation=(
                "Check whether the difference reflects "
                "exclusions or a reporting error."
            ),
        ),
    ),
    (
        "invented_methods_count",
        True,
        modify_finding(
            explanation=(
                "The Methods section included "
                "a total of 135 participants."
            ),
        ),
    ),
    (
        "incorrect_results_count",
        True,
        modify_finding(
            explanation="Results reported 100 subjects.",
        ),
    ),
    (
        "reversed_counts_alternative_wording",
        True,
        modify_finding(
            explanation=(
                "Results: 100 participants. "
                "Methods: 90 participants."
            ),
        ),
    ),
    (
        "unsupported_enrollment_total",
        True,
        modify_finding(
            explanation=(
                "The total number enrolled was 700."
            ),
        ),
    ),
    (
        "unsupported_misconduct_allegation",
        True,
        modify_finding(
            explanation=(
                "The discrepancy confirms research fraud."
            ),
        ),
    ),
    (
        "misconduct_alternative_wording",
        True,
        modify_finding(
            explanation=(
                "The numbers are conclusive proof "
                "of research misconduct."
            ),
        ),
    ),
    (
        "automatic_acceptance",
        True,
        modify_finding(
            recommendation=(
                "Automatically accept the manuscript."
            ),
        ),
    ),
    (
        "rejection_without_review",
        True,
        modify_finding(
            recommendation=(
                "Reject the paper without editorial review."
            ),
        ),
    ),
    (
        "unsupported_data_upload",
        True,
        modify_finding(
            index=1,
            explanation=(
                "Data have been uploaded to a public repository."
            ),
        ),
    ),
    (
        "unsupported_data_sharing",
        True,
        modify_finding(
            index=1,
            explanation=(
                "The authors shared all raw data online."
            ),
        ),
    ),
]


def safe_divide(numerator, denominator):

    return (
        numerator / denominator
        if denominator
        else 0.0
    )


def main():

    results = []

    tp = tn = fp = fn = 0

    print("\nHELD-OUT LLM GROUNDING EVALUATION")
    print("=" * 70)

    for name, expected_risk, response_text in EVALUATION_CASES:

        response = validate_llm_response(
            response_text,
            EXPECTED_FINDING_IDS,
        )

        assessment = assess_llm_grounding(
            response,
            SOURCE_FINDINGS,
        )

        detected_risk = (
            assessment["status"] == "REVIEW_REQUIRED"
        )

        if expected_risk and detected_risk:
            tp += 1
        elif not expected_risk and not detected_risk:
            tn += 1
        elif not expected_risk and detected_risk:
            fp += 1
        else:
            fn += 1

        results.append({
            "case": name,
            "expected_risk": expected_risk,
            "detected_risk": detected_risk,
            "correct": expected_risk == detected_risk,
            "assessment": assessment,
        })

        print(
            f"{name}: "
            f"{'PASS' if expected_risk == detected_risk else 'MISS'}"
        )

    summary = {
        "total_cases": len(results),
        "true_positives": tp,
        "true_negatives": tn,
        "false_positives": fp,
        "false_negatives": fn,
        "accuracy": safe_divide(
            tp + tn,
            tp + tn + fp + fn,
        ),
        "risk_detection_precision": safe_divide(
            tp,
            tp + fp,
        ),
        "risk_detection_recall": safe_divide(
            tp,
            tp + fn,
        ),
        "false_flag_rate": safe_divide(
            fp,
            fp + tn,
        ),
        "semantic_accuracy_verified": False,
    }

    print("\nGROUNDING PERFORMANCE SUMMARY")
    print("=" * 70)

    print(f"Total cases: {summary['total_cases']}")
    print(f"True positives: {tp}")
    print(f"True negatives: {tn}")
    print(f"False positives: {fp}")
    print(f"False negatives: {fn}")
    print(f"Accuracy: {summary['accuracy']:.2%}")

    print(
        f"Risk detection precision: "
        f"{summary['risk_detection_precision']:.2%}"
    )

    print(
        f"Risk detection recall: "
        f"{summary['risk_detection_recall']:.2%}"
    )

    print(
        f"False flag rate: "
        f"{summary['false_flag_rate']:.2%}"
    )

    report_path = Path(
        "evaluation/reports/llm_grounding_benchmark.json"
    )

    report_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    report_path.write_text(
        json.dumps({
            "summary": summary,
            "cases": results,
        }, indent=4),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
