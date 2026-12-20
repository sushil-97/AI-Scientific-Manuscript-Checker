import csv
import subprocess
import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def csv_evaluation_report():
    report_path = (
        PROJECT_ROOT
        / "evaluation"
        / "reports"
        / "evaluation_report.csv"
    )

    # Remove any previous report to verify fresh generation
    if report_path.exists():
        report_path.unlink()

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "evaluation.run_evaluation"
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True
    )

    assert result.returncode == 0, (
        result.stdout + result.stderr
    )

    assert report_path.exists()

    with open(
        report_path,
        "r",
        encoding="utf-8",
        newline=""
    ) as report_file:

        reader = csv.DictReader(report_file)

        return {
            "fieldnames": reader.fieldnames,
            "rows": list(reader)
        }


def test_csv_report_creation(csv_evaluation_report):
    assert isinstance(csv_evaluation_report, dict)
    assert isinstance(csv_evaluation_report["rows"], list)


def test_csv_report_column_structure(csv_evaluation_report):
    assert csv_evaluation_report["fieldnames"] == [
        "case_id",
        "detector",
        "expected",
        "raw_prediction",
        "actual",
        "status"
    ]


def test_csv_report_contains_cases(csv_evaluation_report):
    assert len(csv_evaluation_report["rows"]) > 0


def test_csv_report_unique_case_detector_pairs(
    csv_evaluation_report
):
    rows = csv_evaluation_report["rows"]

    case_detector_pairs = [
        (row["case_id"], row["detector"])
        for row in rows
    ]

    assert len(case_detector_pairs) == len(
        set(case_detector_pairs)
    )


def test_csv_report_valid_detector_names(
    csv_evaluation_report
):
    valid_detectors = {
        "randomized_consistency",
        "screening_flow"
    }

    for row in csv_evaluation_report["rows"]:
        assert row["detector"] in valid_detectors


def test_csv_report_valid_expected_classifications(
    csv_evaluation_report
):
    valid_classifications = {
        "CONSISTENT",
        "POTENTIAL_DISCREPANCY",
        "NOT_EVALUATED",
        "INFORMATIONAL_ONLY"
    }

    for row in csv_evaluation_report["rows"]:
        assert row["expected"] in valid_classifications


def test_csv_report_valid_raw_predictions(
    csv_evaluation_report
):
    valid_predictions = {
        "CONSISTENT",
        "POTENTIAL_DISCREPANCY",
        "NOT_EVALUATED",
        "INFORMATIONAL_ONLY",
        ""
    }

    for row in csv_evaluation_report["rows"]:
        assert row["raw_prediction"] in valid_predictions


def test_csv_report_valid_status_values(
    csv_evaluation_report
):
    for row in csv_evaluation_report["rows"]:
        assert row["status"] in {"PASS", "FAIL"}


def test_csv_report_status_consistency(
    csv_evaluation_report
):
    for row in csv_evaluation_report["rows"]:

        expected_status = (
            "PASS"
            if row["actual"] == row["expected"]
            else "FAIL"
        )

        assert row["status"] == expected_status


def test_csv_report_required_fields(
    csv_evaluation_report
):
    required_fields = [
        "case_id",
        "detector",
        "expected",
        "actual",
        "status"
    ]

    for row in csv_evaluation_report["rows"]:
        for field in required_fields:
            assert row[field] is not None
            assert row[field].strip() != ""
