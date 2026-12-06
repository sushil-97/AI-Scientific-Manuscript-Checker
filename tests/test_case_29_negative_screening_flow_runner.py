import csv
import runpy
import sys
from pathlib import Path

import pytest
import manuscript_checker


@pytest.fixture
def negative_screening_case_csv(tmp_path):

    project_root = Path(__file__).resolve().parents[1]

    original_csv = (
        project_root
        / "evaluation"
        / "evaluation_cases.csv"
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

    case["case_id"] = "EVAL_014"
    case["scenario"] = "Unrelated participant populations"
    case["expected_result"] = "NOT_EVALUATED"

    case["expected_screened"] = ""
    case["expected_randomized"] = ""
    case["expected_difference"] = ""

    temporary_csv = (
        tmp_path / "evaluation_cases.csv"
    )

    with temporary_csv.open(
        "w", encoding="utf-8", newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerow(case)

    return temporary_csv


@pytest.mark.parametrize(
    "screening_flow, expected_actual, expected_status",
    [
        pytest.param(
            None,
            "NOT_EVALUATED",
            "PASS",
            id="correctly_withheld_comparison"
        ),
        pytest.param(
            {
                "screened": 150,
                "randomized": 100,
                "difference": 50,
                "interpretation": "INFORMATIONAL_ONLY"
            },
            "UNEXPECTED_EVIDENCE",
            "FAIL",
            id="unexpected_informational_comparison"
        ),
        pytest.param(
            {
                "screened": 100,
                "randomized": 150,
                "difference": -50,
                "interpretation": "POTENTIAL_DISCREPANCY"
            },
            "UNEXPECTED_EVIDENCE",
            "FAIL",
            id="unexpected_discrepancy"
        ),
        pytest.param(
            {},
            "UNEXPECTED_EVIDENCE",
            "FAIL",
            id="unexpected_empty_dictionary"
        )
    ]
)
def test_negative_screening_flow_runner(
    negative_screening_case_csv,
    monkeypatch,
    capsys,
    screening_flow,
    expected_actual,
    expected_status
):

    def mock_analyze_manuscript(file_path):

        return {
            "sample_size_screening": {
                "same_role_comparisons": [],
                "screening_to_randomization": screening_flow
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
            str(negative_screening_case_csv)
        ]
    )

    monkeypatch.setattr(
        sys,
        "path",
        sys.path.copy()
    )

    if expected_status == "FAIL":

        with pytest.raises(SystemExit) as exc_info:

            runpy.run_module(
                "evaluation.run_evaluation",
                run_name="__main__"
            )

        assert exc_info.value.code == (
            "Evaluation failed for: EVAL_014"
        )

    else:

        runpy.run_module(
            "evaluation.run_evaluation",
            run_name="__main__"
        )

    output = capsys.readouterr().out

    assert (
        f"EVAL_014 | Expected: NOT_EVALUATED | "
        f"Actual: {expected_actual} | {expected_status}"
    ) in output

    assert "Total Evaluated: 1" in output

    if expected_status == "PASS":

        assert "Passed: 1" in output
        assert "Failed: 0" in output

        assert (
            "screening_flow: 1/1 passed (100.00%)"
            in output
        )

    else:

        assert "Passed: 0" in output
        assert "Failed: 1" in output

        assert (
            "screening_flow: 0/1 passed (0.00%)"
            in output
        )
