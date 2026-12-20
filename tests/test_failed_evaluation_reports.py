import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent

MISSING_CASE_ID = "__MISSING_REPORT_TEST__"


@pytest.fixture(scope="module")
def failed_evaluation_reports(tmp_path_factory):
    test_dir = tmp_path_factory.mktemp(
        "failed_evaluation_reports"
    )

    csv_path = test_dir / "failed_cases.csv"
    report_dir = test_dir / "reports"

    # Create a deliberately failing evaluation dataset
    with open(
        csv_path,
        "w",
        encoding="utf-8",
        newline=""
    ) as csv_file:

        writer = csv.DictWriter(
            csv_file,
            fieldnames=[
                "case_id",
                "detector",
                "expected_result"
            ]
        )

        writer.writeheader()

        writer.writerow({
            "case_id": MISSING_CASE_ID,
            "detector": "randomized_consistency",
            "expected_result": "CONSISTENT"
        })

    # Ensure the test manuscript does not exist
    manuscript_path = (
        PROJECT_ROOT
        / "evaluation"
        / "manuscripts"
        / f"{MISSING_CASE_ID}.txt"
    )

    assert not manuscript_path.exists()

    # Execute the evaluation runner
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "evaluation.run_evaluation",
            "--csv",
            str(csv_path),
            "--report-dir",
            str(report_dir)
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True
    )

    json_path = report_dir / "evaluation_report.json"
    csv_report_path = report_dir / "evaluation_report.csv"

    assert json_path.exists(), (
        result.stdout + result.stderr
    )

    assert csv_report_path.exists(), (
        result.stdout + result.stderr
    )

    with open(
        json_path,
        "r",
        encoding="utf-8"
    ) as json_file:
        json_report = json.load(json_file)

    with open(
        csv_report_path,
        "r",
        encoding="utf-8",
        newline=""
    ) as csv_file:
        csv_rows = list(csv.DictReader(csv_file))

    return {
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "json": json_report,
        "csv": csv_rows
    }


def test_failed_evaluation_returns_nonzero_exit_code(
    failed_evaluation_reports
):
    assert failed_evaluation_reports["returncode"] != 0


def test_failed_evaluation_generates_both_reports(
    failed_evaluation_reports
):
    assert isinstance(
        failed_evaluation_reports["json"],
        dict
    )

    assert isinstance(
        failed_evaluation_reports["csv"],
        list
    )


def test_failed_evaluation_summary(
    failed_evaluation_reports
):
    summary = failed_evaluation_reports["json"]["summary"]

    assert summary["total_cases"] == 1
    assert summary["passed_cases"] == 0
    assert summary["failed_cases"] == 1
    assert summary["pass_rate"] == 0.0


def test_failed_evaluation_case_tracking(
    failed_evaluation_reports
):
    report = failed_evaluation_reports["json"]

    assert report["failed_case_ids"] == [
        MISSING_CASE_ID
    ]


def test_failed_evaluation_json_case_result(
    failed_evaluation_reports
):
    cases = (
        failed_evaluation_reports["json"]["case_results"]
    )

    assert len(cases) == 1

    case = cases[0]

    assert case["case_id"] == MISSING_CASE_ID
    assert case["detector"] == "randomized_consistency"
    assert case["expected"] == "CONSISTENT"
    assert case["actual"] == "FILE_MISSING"
    assert case["raw_prediction"] is None
    assert case["status"] == "FAIL"


def test_failed_evaluation_csv_case_result(
    failed_evaluation_reports
):
    cases = failed_evaluation_reports["csv"]

    assert len(cases) == 1

    case = cases[0]

    assert case["case_id"] == MISSING_CASE_ID
    assert case["detector"] == "randomized_consistency"
    assert case["expected"] == "CONSISTENT"
    assert case["actual"] == "FILE_MISSING"
    assert case["raw_prediction"] == ""
    assert case["status"] == "FAIL"


def test_failed_evaluation_excluded_metric_cases(
    failed_evaluation_reports
):
    report = failed_evaluation_reports["json"]

    assert report["excluded_metric_cases"] == [
        MISSING_CASE_ID
    ]


def test_failed_evaluation_confusion_matrix(
    failed_evaluation_reports
):
    confusion = (
        failed_evaluation_reports["json"]
        ["overall_metrics"]
        ["confusion_matrix"]
    )

    assert confusion == {
        "TP": 0,
        "TN": 0,
        "FP": 0,
        "FN": 0,
        "ABSTENTION": 0
    }


def test_failed_evaluation_coverage_metrics(
    failed_evaluation_reports
):
    coverage = (
        failed_evaluation_reports["json"]
        ["overall_metrics"]
        ["coverage"]
    )

    assert coverage["total_cases"] == 0
    assert coverage["evaluated_cases"] == 0
    assert coverage["abstained_cases"] == 0
    assert coverage["coverage"] == 0.0
    assert coverage["abstention_rate"] == 0.0


def test_failed_evaluation_detector_metrics(
    failed_evaluation_reports
):
    detector = (
        failed_evaluation_reports["json"]
        ["detector_metrics"]
        ["randomized_consistency"]
    )

    assert detector["total_cases"] == 1
    assert detector["passed_cases"] == 0
    assert detector["failed_cases"] == 1

    assert detector["excluded_metric_cases"] == [
        MISSING_CASE_ID
    ]
