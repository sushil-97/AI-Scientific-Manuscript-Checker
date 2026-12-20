import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_DATASET = (
    PROJECT_ROOT
    / "evaluation"
    / "evaluation_cases.csv"
)


def run_evaluation(dataset_path, report_dir):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "evaluation.run_evaluation",
            "--csv",
            str(dataset_path),
            "--report-dir",
            str(report_dir)
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True
    )

    assert result.returncode == 0, (
        result.stdout + result.stderr
    )

    report_path = report_dir / "evaluation_report.json"

    assert report_path.exists()

    with open(
        report_path,
        "r",
        encoding="utf-8"
    ) as report_file:
        return json.load(report_file)


@pytest.fixture(scope="module")
def fingerprint_reports(tmp_path_factory):
    test_dir = tmp_path_factory.mktemp(
        "dataset_fingerprint"
    )

    original_bytes = DEFAULT_DATASET.read_bytes()

    # Create two datasets with identical contents
    original_dataset = test_dir / "original.csv"
    copied_dataset = test_dir / "copied.csv"

    original_dataset.write_bytes(original_bytes)
    copied_dataset.write_bytes(original_bytes)

    # Create a dataset with modified file contents
    modified_dataset = test_dir / "modified.csv"

    modified_dataset.write_bytes(
        original_bytes + b"\n\n"
    )

    original_report = run_evaluation(
        original_dataset,
        test_dir / "original_reports"
    )

    repeated_report = run_evaluation(
        original_dataset,
        test_dir / "repeated_reports"
    )

    copied_report = run_evaluation(
        copied_dataset,
        test_dir / "copied_reports"
    )

    modified_report = run_evaluation(
        modified_dataset,
        test_dir / "modified_reports"
    )

    default_report = run_evaluation(
        DEFAULT_DATASET,
        test_dir / "default_reports"
    )

    return {
        "original_dataset": original_dataset,
        "copied_dataset": copied_dataset,
        "modified_dataset": modified_dataset,
        "original_report": original_report,
        "repeated_report": repeated_report,
        "copied_report": copied_report,
        "modified_report": modified_report,
        "default_report": default_report
    }


def test_dataset_fingerprint_exists(
    fingerprint_reports
):
    metadata = (
        fingerprint_reports["original_report"]["metadata"]
    )

    assert "dataset_sha256" in metadata


def test_dataset_fingerprint_length(
    fingerprint_reports
):
    fingerprint = (
        fingerprint_reports["original_report"]
        ["metadata"]["dataset_sha256"]
    )

    assert len(fingerprint) == 64


def test_dataset_fingerprint_hexadecimal_format(
    fingerprint_reports
):
    fingerprint = (
        fingerprint_reports["original_report"]
        ["metadata"]["dataset_sha256"]
    )

    assert re.fullmatch(
        r"[0-9a-f]{64}",
        fingerprint
    ) is not None


def test_dataset_fingerprint_accuracy(
    fingerprint_reports
):
    dataset_path = (
        fingerprint_reports["original_dataset"]
    )

    expected_fingerprint = hashlib.sha256(
        dataset_path.read_bytes()
    ).hexdigest()

    actual_fingerprint = (
        fingerprint_reports["original_report"]
        ["metadata"]["dataset_sha256"]
    )

    assert actual_fingerprint == expected_fingerprint


def test_dataset_fingerprint_deterministic(
    fingerprint_reports
):
    original_fingerprint = (
        fingerprint_reports["original_report"]
        ["metadata"]["dataset_sha256"]
    )

    repeated_fingerprint = (
        fingerprint_reports["repeated_report"]
        ["metadata"]["dataset_sha256"]
    )

    assert original_fingerprint == repeated_fingerprint


def test_identical_dataset_contents_same_fingerprint(
    fingerprint_reports
):
    original_fingerprint = (
        fingerprint_reports["original_report"]
        ["metadata"]["dataset_sha256"]
    )

    copied_fingerprint = (
        fingerprint_reports["copied_report"]
        ["metadata"]["dataset_sha256"]
    )

    assert original_fingerprint == copied_fingerprint


def test_modified_dataset_different_fingerprint(
    fingerprint_reports
):
    original_fingerprint = (
        fingerprint_reports["original_report"]
        ["metadata"]["dataset_sha256"]
    )

    modified_fingerprint = (
        fingerprint_reports["modified_report"]
        ["metadata"]["dataset_sha256"]
    )

    assert original_fingerprint != modified_fingerprint


def test_modified_dataset_fingerprint_accuracy(
    fingerprint_reports
):
    modified_dataset = (
        fingerprint_reports["modified_dataset"]
    )

    expected_fingerprint = hashlib.sha256(
        modified_dataset.read_bytes()
    ).hexdigest()

    actual_fingerprint = (
        fingerprint_reports["modified_report"]
        ["metadata"]["dataset_sha256"]
    )

    assert actual_fingerprint == expected_fingerprint


def test_custom_dataset_filename_metadata(
    fingerprint_reports
):
    original_metadata = (
        fingerprint_reports["original_report"]["metadata"]
    )

    copied_metadata = (
        fingerprint_reports["copied_report"]["metadata"]
    )

    modified_metadata = (
        fingerprint_reports["modified_report"]["metadata"]
    )

    assert original_metadata["evaluation_dataset"] == (
        "original.csv"
    )

    assert copied_metadata["evaluation_dataset"] == (
        "copied.csv"
    )

    assert modified_metadata["evaluation_dataset"] == (
        "modified.csv"
    )


def test_default_dataset_fingerprint_accuracy(
    fingerprint_reports
):
    expected_fingerprint = hashlib.sha256(
        DEFAULT_DATASET.read_bytes()
    ).hexdigest()

    actual_fingerprint = (
        fingerprint_reports["default_report"]
        ["metadata"]["dataset_sha256"]
    )

    assert actual_fingerprint == expected_fingerprint


def test_formatting_change_preserves_case_count(
    fingerprint_reports
):
    original_metadata = (
        fingerprint_reports["original_report"]["metadata"]
    )

    modified_metadata = (
        fingerprint_reports["modified_report"]["metadata"]
    )

    assert original_metadata["dataset_case_count"] == (
        modified_metadata["dataset_case_count"]
    )


def test_formatting_change_preserves_evaluation_results(
    fingerprint_reports
):
    original_report = (
        fingerprint_reports["original_report"]
    )

    modified_report = (
        fingerprint_reports["modified_report"]
    )

    assert original_report["summary"] == (
        modified_report["summary"]
    )

    assert original_report["overall_metrics"] == (
        modified_report["overall_metrics"]
    )

    assert original_report["case_results"] == (
        modified_report["case_results"]
    )
