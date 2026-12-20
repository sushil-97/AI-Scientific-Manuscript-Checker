from pathlib import Path

from manuscript_checker import analyze_manuscript


def test_valid_screening_flow_with_prior_study():

    project_root = Path(
        __file__
    ).resolve().parents[1]

    manuscript_path = (
        project_root
        / "evaluation"
        / "manuscripts"
        / "EVAL_020.txt"
    )

    result = analyze_manuscript(
        str(manuscript_path)
    )

    screening_flow = result[
        "sample_size_screening"
    ][
        "screening_to_randomization"
    ]

    assert screening_flow is not None

    assert screening_flow["screened"] == 150

    assert screening_flow["randomized"] == 100

    assert screening_flow["difference"] == 50

    assert screening_flow["interpretation"] == (
        "INFORMATIONAL_ONLY"
    )

    assert screening_flow["evidence"]["section"] == (
        "methods"
    )

    evidence_text = screening_flow["evidence"]["text"]

    assert "150 participants were screened" in evidence_text

    assert "100 participants were randomized" in evidence_text

    assert "60 participants were screened" not in evidence_text
