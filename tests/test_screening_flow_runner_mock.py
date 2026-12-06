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


def test_screening_flow_correct_evidence(
    screening_case_csv,
    monkeypatch,
    capsys
):
    def mock_analyze_manuscript(file_path):
        return {
            "sample_size_screening": {
                "same_role_comparisons": [],
                "screening_to_randomization": {
                    "screened": 69,
                    "randomized": 52,
                    "difference": 17,
                    "interpretation": "INFORMATIONAL_ONLY"
                }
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
            str(screening_case_csv)
        ]
    )

    runpy.run_module(
        "evaluation.run_evaluation",
        run_name="__main__"
    )

    output = capsys.readouterr().out

    assert (
        "EVAL_005 | Expected: INFORMATIONAL_ONLY | "
        "Actual: INFORMATIONAL_ONLY | PASS"
    ) in output

    assert "Total Evaluated: 1" in output
    assert "Passed: 1" in output
    assert "Failed: 0" in output

    assert (
        "screening_flow: 1/1 passed (100.00%)"
    ) in output


def test_screening_flow_incorrect_screened_count(
    screening_case_csv,
    monkeypatch,
    capsys
):
    def mock_analyze_manuscript(file_path):
        return {
            "sample_size_screening": {
                "same_role_comparisons": [],
                "screening_to_randomization": {
                    "screened": 70,
                    "randomized": 52,
                    "difference": 17,
                    "interpretation": "INFORMATIONAL_ONLY"
                }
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
            str(screening_case_csv)
        ]
    )

    with pytest.raises(SystemExit) as exc_info:
        runpy.run_module(
            "evaluation.run_evaluation",
            run_name="__main__"
        )

    assert exc_info.value.code == (
        "Evaluation failed for: EVAL_005"
    )

    output = capsys.readouterr().out

    assert (
        "EVAL_005 | Expected: INFORMATIONAL_ONLY | "
        "Actual: NOT_EVALUATED | FAIL"
    ) in output

    assert "Total Evaluated: 1" in output
    assert "Passed: 0" in output
    assert "Failed: 1" in output

    assert (
        "screening_flow: 0/1 passed (0.00%)"
    ) in output


def test_screening_flow_incorrect_randomized_count(
    screening_case_csv,
    monkeypatch,
    capsys
):
    def mock_analyze_manuscript(file_path):
        return {
            "sample_size_screening": {
                "same_role_comparisons": [],
                "screening_to_randomization": {
                    "screened": 69,
                    "randomized": 53,
                    "difference": 17,
                    "interpretation": "INFORMATIONAL_ONLY"
                }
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
            str(screening_case_csv)
        ]
    )

    with pytest.raises(SystemExit) as exc_info:
        runpy.run_module(
            "evaluation.run_evaluation",
            run_name="__main__"
        )

    assert exc_info.value.code == (
        "Evaluation failed for: EVAL_005"
    )

    output = capsys.readouterr().out

    assert (
        "EVAL_005 | Expected: INFORMATIONAL_ONLY | "
        "Actual: NOT_EVALUATED | FAIL"
    ) in output

    assert "Total Evaluated: 1" in output
    assert "Passed: 0" in output
    assert "Failed: 1" in output

    assert (
        "screening_flow: 0/1 passed (0.00%)"
    ) in output


def test_screening_flow_incorrect_difference(
    screening_case_csv,
    monkeypatch,
    capsys
):
    def mock_analyze_manuscript(file_path):
        return {
            "sample_size_screening": {
                "same_role_comparisons": [],
                "screening_to_randomization": {
                    "screened": 69,
                    "randomized": 52,
                    "difference": 20,
                    "interpretation": "INFORMATIONAL_ONLY"
                }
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
            str(screening_case_csv)
        ]
    )

    with pytest.raises(SystemExit) as exc_info:
        runpy.run_module(
            "evaluation.run_evaluation",
            run_name="__main__"
        )

    assert exc_info.value.code == (
        "Evaluation failed for: EVAL_005"
    )

    output = capsys.readouterr().out

    assert (
        "EVAL_005 | Expected: INFORMATIONAL_ONLY | "
        "Actual: NOT_EVALUATED | FAIL"
    ) in output

    assert "Total Evaluated: 1" in output
    assert "Passed: 0" in output
    assert "Failed: 1" in output

    assert (
        "screening_flow: 0/1 passed (0.00%)"
    ) in output


def test_screening_flow_incorrect_interpretation(
    screening_case_csv,
    monkeypatch,
    capsys
):
    def mock_analyze_manuscript(file_path):
        return {
            "sample_size_screening": {
                "same_role_comparisons": [],
                "screening_to_randomization": {
                    "screened": 69,
                    "randomized": 52,
                    "difference": 17,
                    "interpretation": "POTENTIAL_DISCREPANCY"
                }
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
            str(screening_case_csv)
        ]
    )

    with pytest.raises(SystemExit) as exc_info:
        runpy.run_module(
            "evaluation.run_evaluation",
            run_name="__main__"
        )

    assert exc_info.value.code == (
        "Evaluation failed for: EVAL_005"
    )

    output = capsys.readouterr().out

    assert (
        "EVAL_005 | Expected: INFORMATIONAL_ONLY | "
        "Actual: NOT_EVALUATED | FAIL"
    ) in output

    assert "Total Evaluated: 1" in output
    assert "Passed: 0" in output
    assert "Failed: 1" in output

    assert (
        "screening_flow: 0/1 passed (0.00%)"
    ) in output


def test_screening_flow_missing_evidence(
    screening_case_csv,
    monkeypatch,
    capsys
):
    def mock_analyze_manuscript(file_path):
        return {
            "sample_size_screening": {
                "same_role_comparisons": []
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
            str(screening_case_csv)
        ]
    )

    with pytest.raises(SystemExit) as exc_info:
        runpy.run_module(
            "evaluation.run_evaluation",
            run_name="__main__"
        )

    assert exc_info.value.code == (
        "Evaluation failed for: EVAL_005"
    )

    output = capsys.readouterr().out

    assert (
        "EVAL_005 | Expected: INFORMATIONAL_ONLY | "
        "Actual: NOT_EVALUATED | FAIL"
    ) in output

    assert "Total Evaluated: 1" in output
    assert "Passed: 0" in output
    assert "Failed: 1" in output

    assert (
        "screening_flow: 0/1 passed (0.00%)"
    ) in output
