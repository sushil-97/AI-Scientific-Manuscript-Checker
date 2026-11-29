
from pathlib import Path
from manuscript_checker import analyze_manuscript


def test_previous_study_randomized_counts_excluded():
    project_root = Path(__file__).resolve().parents[1]

    manuscript_path = (
        project_root
        / "evaluation"
        / "manuscripts"
        / "EVAL_011.txt"
    )

    result = analyze_manuscript(str(manuscript_path))

    comparisons = result[
        "sample_size_screening"
    ]["same_role_comparisons"]

    randomized_comparisons = [
        comparison
        for comparison in comparisons
        if comparison["role"] == "RANDOMIZED"
    ]

    assert len(randomized_comparisons) == 1

    comparison = randomized_comparisons[0]

    assert comparison["sections"] == {
        "abstract": [80],
        "methods": [80],
        "results": [80]
    }

    assert comparison["result"] == "CONSISTENT"


def test_previous_study_consistency_does_not_hide_discrepancy():
    project_root = Path(__file__).resolve().parents[1]

    manuscript_path = (
        project_root
        / "evaluation"
        / "manuscripts"
        / "EVAL_012.txt"
    )

    result = analyze_manuscript(str(manuscript_path))

    comparisons = result[
        "sample_size_screening"
    ]["same_role_comparisons"]

    randomized_comparisons = [
        comparison
        for comparison in comparisons
        if comparison["role"] == "RANDOMIZED"
    ]

    assert len(randomized_comparisons) == 1

    comparison = randomized_comparisons[0]

    assert comparison["sections"] == {
        "abstract": [120],
        "methods": [120],
        "results": [110]
    }

    assert comparison["result"] == "POTENTIAL_DISCREPANCY"

