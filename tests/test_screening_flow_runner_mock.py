import pytest
import csv
import runpy
import sys
from pathlib import Path

import manuscript_checker


@pytest.fixture
def screening_case_csv(tmp_path):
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
            if row["case_id"] == "EVAL_005"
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



SCREENING_FLOW_CASES = [
    pytest.param(
        {
            "screened": 69,
            "randomized": 52,
            "difference": 17,
            "interpretation": "INFORMATIONAL_ONLY"
        },
        "INFORMATIONAL_ONLY",
        "PASS",
        id="correct_evidence"
    ),

    pytest.param(
        {
            "screened": 70,
            "randomized": 52,
            "difference": 17,
            "interpretation": "INFORMATIONAL_ONLY"
        },
        "EVIDENCE_MISMATCH",
        "FAIL",
        id="incorrect_screened_count"
    ),

    pytest.param(
        {
            "screened": 69,
            "randomized": 53,
            "difference": 17,
            "interpretation": "INFORMATIONAL_ONLY"
        },
        "EVIDENCE_MISMATCH",
        "FAIL",
        id="incorrect_randomized_count"
    ),

    pytest.param(
        {
            "screened": 69,
            "randomized": 52,
            "difference": 20,
            "interpretation": "INFORMATIONAL_ONLY"
        },
        "EVIDENCE_MISMATCH",
        "FAIL",
        id="incorrect_difference"
    ),

    pytest.param(
        {
            "screened": 69,
            "randomized": 52,
            "difference": 17,
            "interpretation": "POTENTIAL_DISCREPANCY"
        },
        "CLASSIFICATION_MISMATCH",
        "FAIL",
        id="incorrect_interpretation"
    ),


    pytest.param(
        None,
        "EVIDENCE_MISMATCH",
        "FAIL",
        id="missing_evidence"
    ),

    pytest.param(
        {
            "screened": 69,
            "randomized": 52,
            "difference": 17
        },
        "CLASSIFICATION_MISMATCH",
        "FAIL",
        id="missing_interpretation"
    ),

    pytest.param(
        {
            "screened": 70,
            "randomized": 52,
            "difference": 17,
            "interpretation": "POTENTIAL_DISCREPANCY"
        },
        "EVIDENCE_MISMATCH",
        "FAIL",
        id="evidence_and_classification_mismatch"
    )
]



@pytest.mark.parametrize(
    "screening_flow, expected_actual, expected_status",
    SCREENING_FLOW_CASES
)
def test_screening_flow_evaluation(
    screening_case_csv,
    monkeypatch,
    capsys,
    screening_flow,
    expected_actual,
    expected_status
):
    def mock_analyze_manuscript(file_path):
        sample_size_screening = {
            "same_role_comparisons": []
        }

        if screening_flow is not None:
            sample_size_screening[
                "screening_to_randomization"
            ] = screening_flow

        return {
            "sample_size_screening": sample_size_screening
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
            str(screening_case_csv)
        ]
    )

    if expected_status == "FAIL":
        with pytest.raises(SystemExit) as exc_info:
            runpy.run_module(
                "evaluation.run_evaluation",
                run_name="__main__"
            )

        assert exc_info.value.code == (
            "Evaluation failed for: EVAL_005"
        )

    else:
        runpy.run_module(
            "evaluation.run_evaluation",
            run_name="__main__"
        )

    output = capsys.readouterr().out

    assert (
        f"EVAL_005 | Expected: INFORMATIONAL_ONLY | "
        f"Actual: {expected_actual} | {expected_status}"
    ) in output

    assert "Total Evaluated: 1" in output

    if expected_status == "PASS":
        assert "Passed: 1" in output
        assert "Failed: 0" in output

        assert (
            "screening_flow: 1/1 passed (100.00%)"
        ) in output

    else:
        assert "Passed: 0" in output
        assert "Failed: 1" in output

        assert (
            "screening_flow: 0/1 passed (0.00%)"
        ) in output
