import csv
import hashlib
import json
import platform
import subprocess
import sys

from datetime import datetime, timezone, timedelta
from pathlib import Path
from importlib.metadata import distributions, version
import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATH = (
    PROJECT_ROOT
    / "evaluation"
    / "evaluation_cases.csv"
)


@pytest.fixture(scope="module")
def reproducibility_report(tmp_path_factory):
    report_dir = tmp_path_factory.mktemp(
        "reproducibility_metadata"
    )

    started_at = datetime.now(timezone.utc)

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "evaluation.run_evaluation",
            "--report-dir",
            str(report_dir)
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True
    )

    finished_at = datetime.now(timezone.utc)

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
        report = json.load(report_file)

    return {
        "report": report,
        "started_at": started_at,
        "finished_at": finished_at
    }


def test_reproducibility_metadata_exists(
    reproducibility_report
):
    report = reproducibility_report["report"]

    assert "metadata" in report
    assert isinstance(report["metadata"], dict)


def test_reproducibility_metadata_structure(
    reproducibility_report
):
    metadata = (
        reproducibility_report["report"]["metadata"]
    )

    assert set(metadata.keys()) == {
        "report_schema_version",
        "git_commit_sha",
        "git_working_tree_status",
        "generated_at_utc",
        "python_version",
        "python_implementation",
        "dependency_versions",
        "operating_system",
        "operating_system_release",
        "machine_architecture",
        "evaluation_dataset",
        "dataset_sha256",
        "manuscript_dataset_sha256",
        "manuscript_fingerprints",
        "manuscript_count",
        "missing_manuscript_count",
        "dataset_case_count",
        "detectors"
    }


def test_report_schema_version(
    reproducibility_report
):
    metadata = (
        reproducibility_report["report"]["metadata"]
    )

    assert metadata["report_schema_version"] == "1.0"


def test_metadata_timestamp_validity(
    reproducibility_report
):
    metadata = (
        reproducibility_report["report"]["metadata"]
    )

    timestamp = datetime.fromisoformat(
        metadata["generated_at_utc"]
    )

    assert isinstance(timestamp, datetime)
    assert timestamp.tzinfo is not None


def test_metadata_timestamp_uses_utc(
    reproducibility_report
):
    metadata = (
        reproducibility_report["report"]["metadata"]
    )

    timestamp = datetime.fromisoformat(
        metadata["generated_at_utc"]
    )

    assert timestamp.utcoffset() == timedelta(0)


def test_metadata_timestamp_matches_execution(
    reproducibility_report
):
    metadata = (
        reproducibility_report["report"]["metadata"]
    )

    timestamp = datetime.fromisoformat(
        metadata["generated_at_utc"]
    )

    assert (
        reproducibility_report["started_at"]
        <= timestamp
        <= reproducibility_report["finished_at"]
    )


def test_metadata_python_version(
    reproducibility_report
):
    metadata = (
        reproducibility_report["report"]["metadata"]
    )

    assert metadata["python_version"] == (
        platform.python_version()
    )


def test_metadata_python_implementation(
    reproducibility_report
):
    metadata = (
        reproducibility_report["report"]["metadata"]
    )

    assert metadata["python_implementation"] == (
        platform.python_implementation()
    )


def test_metadata_operating_system(
    reproducibility_report
):
    metadata = (
        reproducibility_report["report"]["metadata"]
    )

    assert metadata["operating_system"] == (
        platform.system()
    )


def test_metadata_operating_system_release(
    reproducibility_report
):
    metadata = (
        reproducibility_report["report"]["metadata"]
    )

    assert metadata["operating_system_release"] == (
        platform.release()
    )


def test_metadata_machine_architecture(
    reproducibility_report
):
    metadata = (
        reproducibility_report["report"]["metadata"]
    )

    assert metadata["machine_architecture"] == (
        platform.machine()
    )


def test_metadata_dataset_filename(
    reproducibility_report
):
    metadata = (
        reproducibility_report["report"]["metadata"]
    )

    assert metadata["evaluation_dataset"] == (
        DATASET_PATH.name
    )


def test_metadata_dataset_fingerprint(
    reproducibility_report
):
    metadata = (
        reproducibility_report["report"]["metadata"]
    )

    expected_fingerprint = hashlib.sha256(
        DATASET_PATH.read_bytes()
    ).hexdigest()

    assert metadata["dataset_sha256"] == (
        expected_fingerprint
    )


def test_metadata_dataset_case_count(
    reproducibility_report
):
    metadata = (
        reproducibility_report["report"]["metadata"]
    )

    with open(
        DATASET_PATH,
        "r",
        encoding="utf-8",
        newline=""
    ) as dataset_file:

        expected_case_count = len(
            list(csv.DictReader(dataset_file))
        )

    assert metadata["dataset_case_count"] == (
        expected_case_count
    )


def test_metadata_case_count_consistency(
    reproducibility_report
):
    report = reproducibility_report["report"]
    metadata = report["metadata"]

    assert metadata["dataset_case_count"] == (
        report["summary"]["total_cases"]
    )

    assert metadata["dataset_case_count"] == len(
        report["case_results"]
    )


def test_metadata_detector_consistency(
    reproducibility_report
):
    report = reproducibility_report["report"]
    metadata = report["metadata"]

    expected_detectors = sorted({
        case["detector"]
        for case in report["case_results"]
    })

    assert metadata["detectors"] == expected_detectors

    assert metadata["detectors"] == sorted(
        report["detector_metrics"].keys()
    )

def test_dependency_metadata_exists(
    reproducibility_report
):
    metadata = (
        reproducibility_report["report"]["metadata"]
    )

    assert "dependency_versions" in metadata


def test_dependency_metadata_type(
    reproducibility_report
):
    dependencies = (
        reproducibility_report["report"]
        ["metadata"]["dependency_versions"]
    )

    assert isinstance(dependencies, dict)
    assert len(dependencies) > 0


def test_dependency_package_names(
    reproducibility_report
):
    dependencies = (
        reproducibility_report["report"]
        ["metadata"]["dependency_versions"]
    )

    for package_name in dependencies:
        assert isinstance(package_name, str)
        assert package_name.strip()


def test_dependency_version_values(
    reproducibility_report
):
    dependencies = (
        reproducibility_report["report"]
        ["metadata"]["dependency_versions"]
    )

    for package_version in dependencies.values():
        assert isinstance(package_version, str)
        assert package_version.strip()


def test_dependency_version_accuracy(
    reproducibility_report
):
    dependencies = (
        reproducibility_report["report"]
        ["metadata"]["dependency_versions"]
    )

    for package_name, package_version in dependencies.items():
        assert package_version == version(package_name)


def test_dependency_metadata_completeness(
    reproducibility_report
):
    dependencies = (
        reproducibility_report["report"]
        ["metadata"]["dependency_versions"]
    )

    expected_dependencies = {
        distribution.metadata.get("Name"): distribution.version
        for distribution in distributions()
        if distribution.metadata.get("Name")
        and distribution.version
    }

    assert dependencies == expected_dependencies


def test_dependency_metadata_ordering(
    reproducibility_report
):
    dependencies = (
        reproducibility_report["report"]
        ["metadata"]["dependency_versions"]
    )

    package_names = list(dependencies.keys())

    assert package_names == sorted(
        package_names,
        key=str.lower
    )


def test_pytest_dependency_version(
    reproducibility_report
):
    dependencies = (
        reproducibility_report["report"]
        ["metadata"]["dependency_versions"]
    )

    normalized_dependencies = {
        name.lower(): package_version
        for name, package_version in dependencies.items()
    }

    assert "pytest" in normalized_dependencies

    assert normalized_dependencies["pytest"] == (
        version("pytest")
    )


def test_git_working_tree_metadata_exists(
    reproducibility_report
):
    metadata = (
        reproducibility_report["report"]["metadata"]
    )

    assert "git_working_tree_status" in metadata


def test_git_working_tree_status_type(
    reproducibility_report
):
    status = (
        reproducibility_report["report"]
        ["metadata"]["git_working_tree_status"]
    )

    assert isinstance(status, str)


def test_git_working_tree_status_valid_values(
    reproducibility_report
):
    status = (
        reproducibility_report["report"]
        ["metadata"]["git_working_tree_status"]
    )

    assert status in {
        "CLEAN",
        "DIRTY",
        "UNKNOWN"
    }


def test_git_working_tree_status_accuracy(
    reproducibility_report
):
    actual_status = (
        reproducibility_report["report"]
        ["metadata"]["git_working_tree_status"]
    )

    try:
        result = subprocess.run(
            [
                "git",
                "status",
                "--porcelain",
                "--untracked-files=no"
            ],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=True,
            timeout=10
        )

        expected_status = (
            "DIRTY"
            if result.stdout.strip()
            else "CLEAN"
        )

    except (OSError, subprocess.SubprocessError):
        expected_status = "UNKNOWN"

    assert actual_status == expected_status


def test_git_working_tree_status_serialization(
    reproducibility_report
):
    metadata = (
        reproducibility_report["report"]["metadata"]
    )

    serialized_metadata = json.dumps(metadata)
    restored_metadata = json.loads(serialized_metadata)

    assert restored_metadata[
        "git_working_tree_status"
    ] == metadata[
        "git_working_tree_status"
    ]


def test_git_source_tracking_metadata(
    reproducibility_report
):
    metadata = (
        reproducibility_report["report"]["metadata"]
    )

    assert "git_commit_sha" in metadata
    assert "git_working_tree_status" in metadata

    assert metadata["git_working_tree_status"] in {
        "CLEAN",
        "DIRTY",
        "UNKNOWN"
    }
