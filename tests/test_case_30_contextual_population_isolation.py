from pathlib import Path

from manuscript_checker import analyze_manuscript


def test_unrelated_screening_and_randomized_populations():

    project_root = Path(__file__).resolve().parents[1]

    manuscript_path = (
        project_root
        / "evaluation"
        / "manuscripts"
        / "EVAL_014.txt"
    )

    result = analyze_manuscript(
        str(manuscript_path)
    )

    screening_flow = result[
        "sample_size_screening"
    ].get(
        "screening_to_randomization"
    )

    assert screening_flow is None
