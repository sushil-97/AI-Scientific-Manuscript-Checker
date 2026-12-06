import pytest
import csv
import runpy
import sys
from pathlib import Path

import manuscript_checker



MOCK_EVALUATION_CASES = [
    pytest.param(
        [
            {
                "role": "RANDOMIZED",
                "sections": {
                    "abstract": [150],
                    "methods": [150],
                    "results": [142]
                },
                "result": "POTENTIAL_DISCREPANCY"
            },
            {
                "role": "RANDOMIZED",
                "sections": {
                    "abstract": [80],
                    "methods": [80],
                    "results": [80]
                },
                "result": "CONSISTENT"
            }
        ],
        "CONSISTENT",
        "PASS",
        None,
        id="correct_comparison_selection"
    ),
    pytest.param(
        [
            {
                "role": "RANDOMIZED",
                "sections": {
                    "abstract": [80],
                    "methods": [80],
                    "results": [80]
                },
                "result": "POTENTIAL_DISCREPANCY"
            },
            {
                "role": "RANDOMIZED",
                "sections": {
                    "abstract": [150],
                    "methods": [150],
                    "results": [150]
                },
                "result": "CONSISTENT"
            }
        ],
        "CLASSIFICATION_MISMATCH",
        "FAIL",
        None,
        id="classification_mismatch"
    ),
    pytest.param(
        [
            {
                "role": "RANDOMIZED",
                "sections": {
                    "abstract": [150],
                    "methods": [150],
                    "results": [142]
                },
                "result": "POTENTIAL_DISCREPANCY"
            },
            {
                "role": "RANDOMIZED",
                "sections": {
                    "abstract": [200],
                    "methods": [200],
                    "results": [200]
                },
                "result": "CONSISTENT"
            }
        ],
        "EVIDENCE_MISMATCH",
        "FAIL",
        None,
        id="evidence_mismatch"
    ),
    pytest.param(
        [],
        "EVIDENCE_MISMATCH",
        "FAIL",
        None,
        id="empty_randomized_comparisons"
    ),
    pytest.param(
        [
            {
                "role": "SCREENED",
                "sections": {
                    "abstract": [80],
                    "methods": [80],
                    "results": [80]
                },
                "result": "CONSISTENT"
            }
        ],
        "EVIDENCE_MISMATCH",
        "FAIL",
        None,
        id="non_randomized_comparison"
    ),
    pytest.param(
        [
            {
                "role": "SCREENED",
                "sections": {
                    "abstract": [150],
                    "methods": [150],
                    "results": [140]
                },
                "result": "POTENTIAL_DISCREPANCY"
            },
            {
                "role": "RANDOMIZED",
                "sections": {
                    "abstract": [80],
                    "methods": [80],
                    "results": [80]
                },
                "result": "CONSISTENT"
            }
        ],
        "CONSISTENT",
        "PASS",
        None,
        id="mixed_participant_roles"
    ),
    pytest.param(
        [
            {
                "role": "RANDOMIZED",
                "sections": {
                    "abstract": [80],
                    "methods": [80],
                    "results": [80],
                    "discussion": [80]
                },
                "result": "CONSISTENT"
            }
        ],
        "EVIDENCE_MISMATCH",
        "FAIL",
        None,
        id="strict_validation_extra_section"
    ),
    pytest.param(
        [
            {
                "role": "RANDOMIZED",
                "sections": {
                    "abstract": [80],
                    "methods": [80],
                    "results": [80],
                    "discussion": [80]
                },
                "result": "CONSISTENT"
            }
        ],
        "CONSISTENT",
        "PASS",
        "False",

        id="partial_validation_extra_section"
    ),
    pytest.param(
        [
            {
                "role": "RANDOMIZED",
                "sections": {
                    "abstract": [80],
                    "results": [80]
                },
                "result": "CONSISTENT"
            }
        ],
        "EVIDENCE_MISMATCH",
        "FAIL",
        "False",

        id="partial_validation_missing_required_section"
    ),
    pytest.param(
        [
            {
                "role": "RANDOMIZED",
                "sections": {
                    "abstract": [80],
                    "methods": [80],
                    "results": [75]
                },
                "result": "CONSISTENT"
            }
        ],
        "EVIDENCE_MISMATCH",
        "FAIL",
        "False",

        id="partial_validation_incorrect_count"
    ),
    pytest.param(
        [
            {
                "role": "RANDOMIZED",
                "sections": {
                    "abstract": [80],
                    "methods": [80],
                    "results": [80],
                    "discussion": [80]
                },
                "result": "POTENTIAL_DISCREPANCY"
            }
        ],
        "CLASSIFICATION_MISMATCH",
        "FAIL",
        "False",

        id="partial_validation_classification_mismatch"
    ),
    pytest.param(
        [
            {
                "role": "RANDOMIZED",
                "sections": {
                    "abstract": [80],
                    "methods": [80],
                    "results": [80]
                },
                "result": "POTENTIAL_DISCREPANCY"
            },
            {
                "role": "RANDOMIZED",
                "sections": {
                    "abstract": [80],
                    "methods": [80],
                    "results": [80]
                },
                "result": "CONSISTENT"
            }
        ],
        "CONSISTENT",
        "PASS",
        None,

        id="identical_evidence_conflicting_classifications"
    ),
    pytest.param(
        [
            {
                "role": "RANDOMIZED",
                "sections": {
                    "abstract": [80],
                    "methods": [80],
                    "results": [80]
                },
                "result": "POTENTIAL_DISCREPANCY"
            },
            {
                "role": "RANDOMIZED",
                "sections": {
                    "abstract": [200],
                    "methods": [200],
                    "results": [200]
                },
                "result": "CONSISTENT"
            }
        ],
        "CLASSIFICATION_MISMATCH",
        "FAIL",
        "False",

        id="partial_validation_cross_comparison_isolation"
    ),
    pytest.param(
        [
            {
                "role": "RANDOMIZED",
                "sections": {
                    "abstract": [80],
                    "methods": [80]
                },
                "result": "CONSISTENT"
            },
            {
                "role": "RANDOMIZED",
                "sections": {
                    "results": [80]
                },
                "result": "CONSISTENT"
            }
        ],
        "EVIDENCE_MISMATCH",
        "FAIL",
        "False",

        id="partial_validation_split_evidence"
    ),
    pytest.param(
        [
            {
                "role": "RANDOMIZED",
                "sections": {
                    "abstract": [80],
                    "methods": [80, 150],
                    "results": [80]
                },
                "result": "CONSISTENT"
            }
        ],
        "EVIDENCE_MISMATCH",
        "FAIL",
        "False",
        id="partial_validation_additional_counts"
    )
]















@pytest.fixture
def single_case_csv(tmp_path, request):
    project_root = Path(__file__).resolve().parents[1]

    original_csv = (
        project_root / "evaluation" / "evaluation_cases.csv"
    )

    with original_csv.open(
        "r", encoding="utf-8", newline=""
    ) as file:
        reader = csv.DictReader(file)
        fieldnames = reader.fieldnames

        case = next(
            row for row in reader
            if row["case_id"] == "EVAL_011"
        )

    strict_validation = getattr(
        request, "param", None
    )

    if strict_validation is not None:
        case["strict_validation"] = strict_validation

    temporary_csv = tmp_path / "evaluation_cases.csv"

    with temporary_csv.open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.DictWriter(
            file, fieldnames=fieldnames
        )
        writer.writeheader()
        writer.writerow(case)

    return temporary_csv




@pytest.mark.parametrize(
    "comparisons, expected_actual, expected_status, single_case_csv",
    MOCK_EVALUATION_CASES,
    indirect=["single_case_csv"]
)
def test_mocked_evaluation(
    single_case_csv,
    monkeypatch,
    capsys,
    comparisons,
    expected_actual,
    expected_status
):
    def mock_analyze_manuscript(file_path):
        return {
            "sample_size_screening": {
                "same_role_comparisons": comparisons
            }
        }

    monkeypatch.setattr(
        manuscript_checker,
        "analyze_manuscript",
        mock_analyze_manuscript
    )

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "run_evaluation.py",
            "--csv",
            str(single_case_csv)
        ]
    )

    if expected_status == "FAIL":
        with pytest.raises(SystemExit) as exc_info:
            runpy.run_module(
                "evaluation.run_evaluation",
                run_name="__main__"
            )

        assert exc_info.value.code == (
            "Evaluation failed for: EVAL_011"
        )

    else:
        runpy.run_module(
            "evaluation.run_evaluation",
            run_name="__main__"
        )

    output = capsys.readouterr().out

    assert (
        f"EVAL_011 | Expected: CONSISTENT | "
        f"Actual: {expected_actual} | {expected_status}"
    ) in output

    assert "Total Evaluated: 1" in output

    if expected_status == "PASS":
        assert "Passed: 1" in output
        assert "Failed: 0" in output
    else:
        assert "Passed: 0" in output
        assert "Failed: 1" in output

