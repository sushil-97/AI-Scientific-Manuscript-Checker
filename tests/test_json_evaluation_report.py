import json
import subprocess
import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def evaluation_report(tmp_path_factory):
    report_dir = tmp_path_factory.mktemp("evaluation_report")
    report_path = report_dir / "evaluation_report.json"

    generated_report = (
        PROJECT_ROOT
        / "evaluation"
        / "reports"
        / "evaluation_report.json"
    )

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

    assert generated_report.exists()

    report_path.write_bytes(
        generated_report.read_bytes()
    )

    with open(
        report_path,
        "r",
        encoding="utf-8"
    ) as report_file:
        return json.load(report_file)


def test_json_report_creation(evaluation_report):
    assert isinstance(evaluation_report, dict)


def test_json_report_top_level_structure(evaluation_report):
    assert set(evaluation_report.keys()) == {
        "summary",
        "overall_metrics",
        "detector_metrics",
        "excluded_metric_cases",
        "failed_case_ids",
        "case_results"
    }


def test_json_report_summary_consistency(evaluation_report):
    summary = evaluation_report["summary"]

    assert summary["total_cases"] > 0

    assert summary["total_cases"] == (
        summary["passed_cases"]
        + summary["failed_cases"]
    )

    assert summary["pass_rate"] == pytest.approx(
        summary["passed_cases"]
        / summary["total_cases"]
    )


def test_json_report_overall_metrics_structure(evaluation_report):
    metrics = evaluation_report["overall_metrics"]

    assert set(metrics.keys()) == {
        "confusion_matrix",
        "performance",
        "coverage",
        "abstention",
        "applicability"
    }


def test_json_report_detector_structure(evaluation_report):
    detectors = evaluation_report["detector_metrics"]

    assert "randomized_consistency" in detectors
    assert "screening_flow" in detectors

    for detector in detectors.values():
        assert set(detector.keys()) == {
            "total_cases",
            "passed_cases",
            "failed_cases",
            "metrics",
            "excluded_metric_cases"
        }


def test_json_report_detector_totals(evaluation_report):
    detectors = evaluation_report["detector_metrics"]
    summary = evaluation_report["summary"]

    assert sum(
        detector["total_cases"]
        for detector in detectors.values()
    ) == summary["total_cases"]

    assert sum(
        detector["passed_cases"]
        for detector in detectors.values()
    ) == summary["passed_cases"]

    assert sum(
        detector["failed_cases"]
        for detector in detectors.values()
    ) == summary["failed_cases"]


def test_json_report_case_results(evaluation_report):
    cases = evaluation_report["case_results"]
    summary = evaluation_report["summary"]

    assert len(cases) == summary["total_cases"]

    for case in cases:
        assert set(case.keys()) == {
            "case_id",
            "expected",
            "actual",
            "raw_prediction",
            "status",
            "detector"
        }

        assert case["status"] in {"PASS", "FAIL"}

    assert sum(
        case["status"] == "PASS"
        for case in cases
    ) == summary["passed_cases"]


def test_json_report_confusion_matrix_consistency(
    evaluation_report
):
    metrics = evaluation_report["overall_metrics"]
    confusion = metrics["confusion_matrix"]
    coverage = metrics["coverage"]

    assert sum(confusion.values()) == (
        coverage["total_cases"]
    )

    assert (
        confusion["TP"]
        + confusion["TN"]
        + confusion["FP"]
        + confusion["FN"]
    ) == coverage["evaluated_cases"]

    assert confusion["ABSTENTION"] == (
        coverage["abstained_cases"]
    )


def test_json_report_applicability_consistency(
    evaluation_report
):
    metrics = evaluation_report["overall_metrics"]
    applicability = metrics["applicability"]
    coverage = metrics["coverage"]

    assert (
        applicability["applicable_cases"]
        + applicability["non_applicable_cases"]
    ) == coverage["total_cases"]

    assert (
        applicability["evaluated_applicable_cases"]
        + applicability["missed_applicable_cases"]
    ) == applicability["applicable_cases"]

    assert (
        applicability["correctly_abstained_cases"]
        + applicability["unexpected_evaluations"]
    ) == applicability["non_applicable_cases"]


def test_json_report_excluded_and_failed_cases(
    evaluation_report
):
    cases = evaluation_report["case_results"]

    expected_excluded = [
        case["case_id"]
        for case in cases
        if case["raw_prediction"] is None
    ]

    expected_failed = [
        case["case_id"]
        for case in cases
        if case["status"] == "FAIL"
    ]

    assert evaluation_report["excluded_metric_cases"] == (
        expected_excluded
    )

    assert evaluation_report["failed_case_ids"] == (
        expected_failed
    )
