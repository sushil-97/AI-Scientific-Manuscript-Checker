import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent

MANUSCRIPT_DIR = (
    PROJECT_ROOT / "evaluation" / "manuscripts"
)

MISSING_CASE_ID = "__MISSING_FINGERPRINT_TEST__"


def run_evaluation(report_dir, dataset_path=None):
    command = [
        sys.executable,
        "-m",
        "evaluation.run_evaluation",
        "--report-dir",
        str(report_dir)
    ]

    if dataset_path is not None:
        command.extend([
            "--csv",
            str(dataset_path)
        ])

    result = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True
    )

    report_path = report_dir / "evaluation_report.json"

    assert report_path.exists(), (
        result.stdout + result.stderr
    )

    with open(
        report_path,
        "r",
        encoding="utf-8"
    ) as report_file:
        report = json.load(report_file)

    return result, report


def calculate_manifest_fingerprint(fingerprints):
    manifest = json.dumps(
        fingerprints,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False
    )

    return hashlib.sha256(
        manifest.encode("utf-8")
    ).hexdigest()


@pytest.fixture(scope="module")
def manuscript_reports(tmp_path_factory):
    test_dir = tmp_path_factory.mktemp(
        "manuscript_fingerprints"
    )

    result, original_report = run_evaluation(
        test_dir / "original_reports"
    )

    assert result.returncode == 0, (
        result.stdout + result.stderr
    )

    result, repeated_report = run_evaluation(
        test_dir / "repeated_reports"
    )

    assert result.returncode == 0, (
        result.stdout + result.stderr
    )

    return {
        "original": original_report,
        "repeated": repeated_report
    }


@pytest.fixture(scope="module")
def missing_manuscript_report(tmp_path_factory):
    test_dir = tmp_path_factory.mktemp(
        "missing_manuscript_fingerprint"
    )

    missing_path = (
        MANUSCRIPT_DIR / f"{MISSING_CASE_ID}.txt"
    )

    assert not missing_path.exists()

    dataset_path = test_dir / "missing_cases.csv"

    dataset_path.write_text(
        "case_id,detector,expected_result\n"
        f"{MISSING_CASE_ID},"
        "randomized_consistency,CONSISTENT\n",
        encoding="utf-8"
    )

    result, report = run_evaluation(
        test_dir / "reports",
        dataset_path
    )

    assert result.returncode == 1
    assert "Evaluation failed for:" in result.stderr
    assert MISSING_CASE_ID in result.stderr

    return report


def test_manuscript_fingerprint_metadata_exists(
    manuscript_reports
):
    metadata = manuscript_reports["original"]["metadata"]

    assert "manuscript_dataset_sha256" in metadata
    assert "manuscript_fingerprints" in metadata
    assert "manuscript_count" in metadata
    assert "missing_manuscript_count" in metadata


def test_individual_manuscript_fingerprints_exist(
    manuscript_reports
):
    fingerprints = (
        manuscript_reports["original"]
        ["metadata"]["manuscript_fingerprints"]
    )

    assert isinstance(fingerprints, dict)
    assert len(fingerprints) > 0


def test_individual_manuscript_fingerprint_format(
    manuscript_reports
):
    fingerprints = (
        manuscript_reports["original"]
        ["metadata"]["manuscript_fingerprints"]
    )

    for fingerprint in fingerprints.values():
        assert isinstance(fingerprint, str)

        assert re.fullmatch(
            r"[0-9a-f]{64}",
            fingerprint
        ) is not None


def test_individual_manuscript_fingerprint_accuracy(
    manuscript_reports
):
    fingerprints = (
        manuscript_reports["original"]
        ["metadata"]["manuscript_fingerprints"]
    )

    for case_id, fingerprint in fingerprints.items():
        manuscript_path = (
            MANUSCRIPT_DIR / f"{case_id}.txt"
        )

        assert manuscript_path.exists()

        expected_fingerprint = hashlib.sha256(
            manuscript_path.read_bytes()
        ).hexdigest()

        assert fingerprint == expected_fingerprint


def test_combined_manuscript_fingerprint_format(
    manuscript_reports
):
    fingerprint = (
        manuscript_reports["original"]
        ["metadata"]["manuscript_dataset_sha256"]
    )

    assert re.fullmatch(
        r"[0-9a-f]{64}",
        fingerprint
    ) is not None


def test_combined_manuscript_fingerprint_accuracy(
    manuscript_reports
):
    metadata = manuscript_reports["original"]["metadata"]

    expected_fingerprint = (
        calculate_manifest_fingerprint(
            metadata["manuscript_fingerprints"]
        )
    )

    assert metadata["manuscript_dataset_sha256"] == (
        expected_fingerprint
    )


def test_individual_manuscript_fingerprint_determinism(
    manuscript_reports
):
    original = manuscript_reports["original"]["metadata"]
    repeated = manuscript_reports["repeated"]["metadata"]

    assert original["manuscript_fingerprints"] == (
        repeated["manuscript_fingerprints"]
    )


def test_combined_manuscript_fingerprint_determinism(
    manuscript_reports
):
    original = manuscript_reports["original"]["metadata"]
    repeated = manuscript_reports["repeated"]["metadata"]

    assert original["manuscript_dataset_sha256"] == (
        repeated["manuscript_dataset_sha256"]
    )


def test_manuscript_count_consistency(
    manuscript_reports
):
    metadata = manuscript_reports["original"]["metadata"]

    assert metadata["manuscript_count"] == len(
        metadata["manuscript_fingerprints"]
    )


def test_manuscript_case_identifier_consistency(
    manuscript_reports
):
    report = manuscript_reports["original"]

    expected_case_ids = {
        case["case_id"]
        for case in report["case_results"]
    }

    actual_case_ids = set(
        report["metadata"]["manuscript_fingerprints"]
    )

    assert actual_case_ids == expected_case_ids


def test_default_dataset_has_no_missing_manuscripts(
    manuscript_reports
):
    metadata = manuscript_reports["original"]["metadata"]

    assert metadata["missing_manuscript_count"] == 0

    assert all(
        fingerprint is not None
        for fingerprint in
        metadata["manuscript_fingerprints"].values()
    )


def test_missing_manuscript_fingerprint(
    missing_manuscript_report
):
    metadata = missing_manuscript_report["metadata"]

    assert metadata["manuscript_fingerprints"] == {
        MISSING_CASE_ID: None
    }


def test_missing_manuscript_count(
    missing_manuscript_report
):
    metadata = missing_manuscript_report["metadata"]

    assert metadata["manuscript_count"] == 1
    assert metadata["missing_manuscript_count"] == 1


def test_missing_manuscript_combined_fingerprint(
    missing_manuscript_report
):
    metadata = missing_manuscript_report["metadata"]

    expected_fingerprint = (
        calculate_manifest_fingerprint({
            MISSING_CASE_ID: None
        })
    )

    assert metadata["manuscript_dataset_sha256"] == (
        expected_fingerprint
    )


def test_manifest_order_independence(
    manuscript_reports
):
    fingerprints = (
        manuscript_reports["original"]
        ["metadata"]["manuscript_fingerprints"]
    )

    reversed_fingerprints = dict(
        reversed(list(fingerprints.items()))
    )

    assert calculate_manifest_fingerprint(
        fingerprints
    ) == calculate_manifest_fingerprint(
        reversed_fingerprints
    )


def test_modified_manifest_changes_fingerprint(
    manuscript_reports
):
    fingerprints = (
        manuscript_reports["original"]
        ["metadata"]["manuscript_fingerprints"]
    )

    modified_fingerprints = fingerprints.copy()

    case_id = next(iter(modified_fingerprints))

    modified_fingerprints[case_id] = hashlib.sha256(
        b"Modified manuscript content"
    ).hexdigest()

    assert calculate_manifest_fingerprint(
        fingerprints
    ) != calculate_manifest_fingerprint(
        modified_fingerprints
    )
