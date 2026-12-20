from pathlib import Path

from manuscript_checker import analyze_manuscript


def test_identical_prior_study_regression():

    project_root = Path(
        __file__
    ).resolve().parents[1]

    manuscript_path = (
        project_root
        / "evaluation"
        / "manuscripts"
        / "EVAL_018.txt"
    )

    result = analyze_manuscript(
        str(manuscript_path)
    )

    screening_flow = result[
        "sample_size_screening"
    ][
        "screening_to_randomization"
    ]

    assert screening_flow is None
