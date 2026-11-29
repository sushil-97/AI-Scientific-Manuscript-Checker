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
        id="evidence_mismatch"
    )
]


@pytest.fixture
def single_case_csv(tmp_path):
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



def test_runner_reports_classification_mismatch(
    single_case_csv, monkeypatch, capsys
):
    def mock_analyze_manuscript(file_path):
        return {
            "sample_size_screening": {
                "same_role_comparisons": [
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
                ]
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

    with pytest.raises(SystemExit) as exc_info:
        runpy.run_module(
            "evaluation.run_evaluation",
            run_name="__main__"
        )

    assert exc_info.value.code == (
        "Evaluation failed for: EVAL_011"
    )

    output = capsys.readouterr().out

    assert (
        "EVAL_011 | Expected: CONSISTENT | "
        "Actual: CLASSIFICATION_MISMATCH | FAIL"
    ) in output

    assert "Total Evaluated: 1" in output
    assert "Passed: 0" in output
    assert "Failed: 1" in output



def test_runner_reports_classification_mismatch(
    tmp_path, monkeypatch, capsys
):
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

    temporary_csv = tmp_path / "evaluation_cases.csv"

    with temporary_csv.open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.DictWriter(
            file, fieldnames=fieldnames
        )
        writer.writeheader()
        writer.writerow(case)

    def mock_analyze_manuscript(file_path):
        return {
            "sample_size_screening": {
                "same_role_comparisons": [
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
                ]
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
            str(temporary_csv)
        ]
    )

    with pytest.raises(SystemExit) as exc_info:
        runpy.run_module(
            "evaluation.run_evaluation",
            run_name="__main__"
        )

    assert exc_info.value.code == (
        "Evaluation failed for: EVAL_011"
    )

    output = capsys.readouterr().out

    assert (
        "EVAL_011 | Expected: CONSISTENT | "
        "Actual: CLASSIFICATION_MISMATCH | FAIL"
    ) in output

    assert "Total Evaluated: 1" in output
    assert "Passed: 0" in output
    assert "Failed: 1" in output



def test_runner_reports_evidence_mismatch(
    single_case_csv, monkeypatch, capsys
):
    def mock_analyze_manuscript(file_path):
        return {
            "sample_size_screening": {
                "same_role_comparisons": [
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
                ]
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

    with pytest.raises(SystemExit) as exc_info:
        runpy.run_module(
            "evaluation.run_evaluation",
            run_name="__main__"
        )

    assert exc_info.value.code == (
        "Evaluation failed for: EVAL_011"
    )

    output = capsys.readouterr().out

    assert (
        "EVAL_011 | Expected: CONSISTENT | "
        "Actual: EVIDENCE_MISMATCH | FAIL"
    ) in output

    assert "Total Evaluated: 1" in output
    assert "Passed: 0" in output
    assert "Failed: 1" in output


@pytest.mark.parametrize(
    "comparisons, expected_actual, expected_status",
    MOCK_EVALUATION_CASES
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

