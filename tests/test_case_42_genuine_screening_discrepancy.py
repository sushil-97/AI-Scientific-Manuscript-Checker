from pathlib import Path

from manuscript_checker import analyze_manuscript


def test_genuine_screening_discrepancy_with_prior_study():

    project_root = Path(
        __file__
    ).resolve().parents[1]

    manuscript_path = (
        project_root
        / "evaluation"
        / "manuscripts"
        / "EVAL_019.txt"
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

    assert screening_flow["screened"] == 80

    assert screening_flow["randomized"] == 100

    assert screening_flow["difference"] == -20

    assert screening_flow["interpretation"] == (
        "POTENTIAL_DISCREPANCY"
    )

    assert screening_flow["evidence"]["section"] == (
        "methods"
    )

    evidence_text = screening_flow["evidence"]["text"]

    assert "80 participants were screened" in evidence_text

    assert "100 participants were randomized" in evidence_text

    assert "200 participants were screened" not in evidence_text
