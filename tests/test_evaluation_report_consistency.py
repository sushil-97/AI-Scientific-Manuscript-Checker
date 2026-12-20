import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def evaluation_reports():
    report_dir = (
        PROJECT_ROOT / "evaluation" / "reports"
    )

    json_path = report_dir / "evaluation_report.json"
    csv_path = report_dir / "evaluation_report.csv"

    # Remove previous reports to verify fresh generation
    for report_path in [json_path, csv_path]:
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

    assert json_path.exists()
    assert csv_path.exists()

    with open(
        json_path,
        "r",
        encoding="utf-8"
    ) as json_file:
        json_report = json.load(json_file)

    with open(
        csv_path,
        "r",
        encoding="utf-8",
        newline=""
    ) as csv_file:
        csv_rows = list(csv.DictReader(csv_file))

    return {
        "json": json_report,
        "csv": csv_rows
    }


def test_json_csv_total_case_consistency(
    evaluation_reports
):
    json_report = evaluation_reports["json"]
    csv_rows = evaluation_reports["csv"]

    assert len(json_report["case_results"]) == len(csv_rows)

    assert json_report["summary"]["total_cases"] == len(
        csv_rows
    )


def test_json_csv_case_identifier_consistency(
    evaluation_reports
):
    json_cases = evaluation_reports["json"]["case_results"]
    csv_cases = evaluation_reports["csv"]

    json_identifiers = [
        (case["case_id"], case["detector"])
        for case in json_cases
    ]

    csv_identifiers = [
        (case["case_id"], case["detector"])
        for case in csv_cases
    ]

    assert json_identifiers == csv_identifiers


def test_json_csv_case_result_consistency(
    evaluation_reports
):
    json_cases = evaluation_reports["json"]["case_results"]
    csv_cases = evaluation_reports["csv"]

    assert len(json_cases) == len(csv_cases)

    for json_case, csv_case in zip(json_cases, csv_cases):

        for field in [
            "case_id",
            "detector",
            "expected",
            "actual",
            "status"
        ]:
            assert json_case[field] == csv_case[field]


def test_json_csv_raw_prediction_consistency(
    evaluation_reports
):
    json_cases = evaluation_reports["json"]["case_results"]
    csv_cases = evaluation_reports["csv"]

    assert len(json_cases) == len(csv_cases)

    for json_case, csv_case in zip(json_cases, csv_cases):

        json_prediction = json_case["raw_prediction"]

        expected_csv_prediction = (
            ""
            if json_prediction is None
            else json_prediction
        )

        assert csv_case["raw_prediction"] == (
            expected_csv_prediction
        )


def test_json_csv_pass_fail_consistency(
    evaluation_reports
):
    summary = evaluation_reports["json"]["summary"]
    csv_cases = evaluation_reports["csv"]

    csv_passed = sum(
        case["status"] == "PASS"
        for case in csv_cases
    )

    csv_failed = sum(
        case["status"] == "FAIL"
        for case in csv_cases
    )

    assert summary["passed_cases"] == csv_passed
    assert summary["failed_cases"] == csv_failed


def test_json_csv_detector_totals_consistency(
    evaluation_reports
):
    detector_metrics = (
        evaluation_reports["json"]["detector_metrics"]
    )

    csv_cases = evaluation_reports["csv"]

    assert set(detector_metrics) == {
        case["detector"]
        for case in csv_cases
    }

    for detector_name, detector_data in detector_metrics.items():

        detector_rows = [
            case
            for case in csv_cases
            if case["detector"] == detector_name
        ]

        assert detector_data["total_cases"] == len(
            detector_rows
        )

        assert detector_data["passed_cases"] == sum(
            case["status"] == "PASS"
            for case in detector_rows
        )

        assert detector_data["failed_cases"] == sum(
            case["status"] == "FAIL"
            for case in detector_rows
        )


def test_json_csv_excluded_cases_consistency(
    evaluation_reports
):
    json_report = evaluation_reports["json"]
    csv_cases = evaluation_reports["csv"]

    csv_excluded = [
        case["case_id"]
        for case in csv_cases
        if case["raw_prediction"] == ""
    ]

    assert json_report["excluded_metric_cases"] == (
        csv_excluded
    )


def test_json_csv_failed_cases_consistency(
    evaluation_reports
):
    json_report = evaluation_reports["json"]
    csv_cases = evaluation_reports["csv"]

    csv_failed = [
        case["case_id"]
        for case in csv_cases
        if case["status"] == "FAIL"
    ]

    assert json_report["failed_case_ids"] == csv_failed
