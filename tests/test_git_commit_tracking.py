import json
import re
import subprocess
import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def get_expected_git_commit():
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=True,
            timeout=10
        )

        return result.stdout.strip() or None

    except (OSError, subprocess.SubprocessError):
        return None


@pytest.fixture(scope="module")
def git_tracking_reports(tmp_path_factory):
    test_dir = tmp_path_factory.mktemp(
        "git_commit_tracking"
    )

    reports = []

    for run_number in range(2):
        report_dir = test_dir / f"run_{run_number}"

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

        assert result.returncode == 0, (
            result.stdout + result.stderr
        )

        report_path = (
            report_dir / "evaluation_report.json"
        )

        assert report_path.exists()

        with open(
            report_path,
            "r",
            encoding="utf-8"
        ) as report_file:
            reports.append(json.load(report_file))

    return {
        "original": reports[0],
        "repeated": reports[1],
        "expected_commit": get_expected_git_commit()
    }


def test_git_commit_metadata_exists(
    git_tracking_reports
):
    metadata = (
        git_tracking_reports["original"]["metadata"]
    )

    assert "git_commit_sha" in metadata


def test_git_commit_metadata_type(
    git_tracking_reports
):
    commit_sha = (
        git_tracking_reports["original"]
        ["metadata"]["git_commit_sha"]
    )

    assert commit_sha is None or isinstance(
        commit_sha,
        str
    )


def test_git_commit_sha_format(
    git_tracking_reports
):
    commit_sha = (
        git_tracking_reports["original"]
        ["metadata"]["git_commit_sha"]
    )

    if commit_sha is None:
        pytest.skip("Git commit is unavailable")

    assert re.fullmatch(
        r"(?:[0-9a-f]{40}|[0-9a-f]{64})",
        commit_sha
    ) is not None


def test_git_commit_sha_accuracy(
    git_tracking_reports
):
    actual_commit = (
        git_tracking_reports["original"]
        ["metadata"]["git_commit_sha"]
    )

    expected_commit = (
        git_tracking_reports["expected_commit"]
    )

    assert actual_commit == expected_commit


def test_git_commit_sha_determinism(
    git_tracking_reports
):
    original_commit = (
        git_tracking_reports["original"]
        ["metadata"]["git_commit_sha"]
    )

    repeated_commit = (
        git_tracking_reports["repeated"]
        ["metadata"]["git_commit_sha"]
    )

    assert original_commit == repeated_commit


def test_git_commit_availability_consistency(
    git_tracking_reports
):
    expected_commit = (
        git_tracking_reports["expected_commit"]
    )

    actual_commit = (
        git_tracking_reports["original"]
        ["metadata"]["git_commit_sha"]
    )

    if expected_commit is not None:
        assert actual_commit is not None
        assert len(actual_commit) in (40, 64)

    else:
        assert actual_commit is None
