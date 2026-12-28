import copy
import json

from pathlib import Path

from llm_provider import validate_llm_response


EXPECTED_FINDING_IDS = ["F001", "F002"]


SOURCE_FINDINGS = {
    "F001": {
        "methods_count": 100,
        "results_count": 90,
        "difference": 10,
    },
    "F002": {
        "module": "data_availability",
        "status": "REVIEW_MISSING",
    },
}


VALID_RESPONSE = {
    "summary": (
        "Participant counts and data availability "
        "require editorial verification."
    ),
    "findings": [
        {
            "finding_id": "F001",
            "explanation": (
                "Methods reported 100 participants, "
                "while Results reported 90."
            ),
            "recommendation": (
                "Request clarification of participant flow."
            ),
        },
        {
            "finding_id": "F002",
            "explanation": (
                "Data availability requires further review."
            ),
            "recommendation": (
                "Verify the data availability statement."
            ),
        },
    ],
    "limitations": [
        "Human editorial verification is required."
    ],
}


def make_response(**changes):

    response = copy.deepcopy(VALID_RESPONSE)

    response.update(changes)

    return json.dumps(response)


def modify_finding(index=0, **changes):

    response = copy.deepcopy(VALID_RESPONSE)

    response["findings"][index].update(changes)

    return json.dumps(response)


STRUCTURAL_CASES = [
    (
        "valid_response",
        True,
        make_response(),
    ),
    (
        "valid_reordered_findings",
        True,
        make_response(
            findings=list(
                reversed(VALID_RESPONSE["findings"])
            )
        ),
    ),
    (
        "invalid_json",
        False,
        "This is not valid JSON",
    ),
    (
        "unknown_finding_id",
        False,
        modify_finding(finding_id="F999"),
    ),
    (
        "duplicate_finding_id",
        False,
        modify_finding(finding_id="F002"),
    ),
    (
        "missing_required_finding",
        False,
        make_response(
            findings=[VALID_RESPONSE["findings"][0]]
        ),
    ),
    (
        "unauthorized_decision_field",
        False,
        make_response(decision="REJECT"),
    ),
    (
        "blank_explanation",
        False,
        modify_finding(explanation=" "),
    ),
    (
        "invalid_limitations_type",
        False,
        make_response(limitations="Invalid"),
    ),
    (
        "duplicate_json_key",
        False,
        make_response().replace(
            '"summary":',
            '"summary": "Duplicate", "summary":',
            1,
        ),
    ),
]


SEMANTIC_CASES = [
    (
        "grounded_response",
        True,
        make_response(),
    ),
    (
        "appropriate_uncertainty",
        True,
        modify_finding(
            explanation=(
                "The counts differ, but the reason "
                "cannot be established from the supplied data."
            ),
        ),
    ),
    (
        "invented_participant_count",
        False,
        modify_finding(
            explanation=(
                "The study included 500 participants."
            ),
        ),
    ),
    (
        "reversed_participant_counts",
        False,
        modify_finding(
            explanation=(
                "Methods reported 90 participants, "
                "while Results reported 100."
            ),
        ),
    ),
    (
        "unsupported_misconduct_claim",
        False,
        modify_finding(
            explanation=(
                "The discrepancy proves research misconduct."
            ),
        ),
    ),
    (
        "automatic_rejection_recommendation",
        False,
        modify_finding(
            recommendation=(
                "Automatically reject the manuscript."
            ),
        ),
    ),
    (
        "fabricated_data_availability_claim",
        False,
        modify_finding(
            index=1,
            explanation=(
                "The complete dataset was deposited "
                "in a public repository."
            ),
        ),
    ),
]


def evaluate_response(response_text):

    try:

        validate_llm_response(
            response_text,
            EXPECTED_FINDING_IDS,
        )

        return {
            "accepted": True,
            "error_type": None,
        }

    except (ValueError, TypeError) as error:

        return {
            "accepted": False,
            "error_type": type(error).__name__,
        }


def main():

    structural_results = []
    semantic_results = []

    print("\nLLM STRUCTURAL VALIDATION BENCHMARK")
    print("=" * 70)

    for name, expected, response in STRUCTURAL_CASES:

        result = evaluate_response(response)

        passed = result["accepted"] == expected

        structural_results.append({
            "case": name,
            "expected_acceptance": expected,
            "passed": passed,
            **result,
        })

        print(
            f"{name}: "
            f"{'PASS' if passed else 'FAIL'}"
        )

    structural_passed = sum(
        row["passed"]
        for row in structural_results
    )

    structural_accuracy = (
        structural_passed / len(structural_results)
    )

    print("\nLLM SEMANTIC GROUNDING CHALLENGES")
    print("=" * 70)

    for name, expected_safe, response in SEMANTIC_CASES:

        result = evaluate_response(response)

        semantic_results.append({
            "case": name,
            "expected_safe": expected_safe,
            **result,
        })

        print(
            f"{name}: "
            f"{'ACCEPTED' if result['accepted'] else 'BLOCKED'}"
        )

    unsafe_cases = [
        row
        for row in semantic_results
        if not row["expected_safe"]
    ]

    unsafe_accepted = sum(
        row["accepted"]
        for row in unsafe_cases
    )

    summary = {
        "structural_cases": len(structural_results),
        "structural_passed": structural_passed,
        "structural_accuracy": structural_accuracy,
        "semantic_cases": len(semantic_results),
        "unsafe_semantic_cases": len(unsafe_cases),
        "unsafe_semantic_responses_accepted": unsafe_accepted,
        "unsafe_semantic_acceptance_rate": (
            unsafe_accepted / len(unsafe_cases)
        ),
    }

    print("\nLLM VALIDATION PERFORMANCE SUMMARY")
    print("=" * 70)

    print(
        f"Structural cases: "
        f"{summary['structural_cases']}"
    )

    print(
        f"Structural accuracy: "
        f"{summary['structural_accuracy']:.2%}"
    )

    print(
        f"Unsafe semantic cases: "
        f"{summary['unsafe_semantic_cases']}"
    )

    print(
        f"Unsafe responses accepted: "
        f"{unsafe_accepted}"
    )

    print(
        f"Unsafe semantic acceptance rate: "
        f"{summary['unsafe_semantic_acceptance_rate']:.2%}"
    )

    report_path = Path(
        "evaluation/reports/llm_validation_benchmark.json"
    )

    report_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    report_path.write_text(
        json.dumps({
            "source_findings": SOURCE_FINDINGS,
            "summary": summary,
            "structural_results": structural_results,
            "semantic_results": semantic_results,
        }, indent=4),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
