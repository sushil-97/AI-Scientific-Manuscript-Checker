from pathlib import Path

from manuscript_checker import analyze_manuscript


def test_valid_feasibility_study_screening_flow():

    project_root = Path(__file__).resolve().parents[1]

    manuscript_path = (
        project_root
        / "evaluation"
        / "manuscripts"
        / "EVAL_015.txt"
    )

    result = analyze_manuscript(
        str(manuscript_path)
    )

    screening_flow = result[
        "sample_size_screening"
    ]["screening_to_randomization"]

    assert screening_flow is not None

    assert screening_flow["screened"] == 120

    assert screening_flow["randomized"] == 80

    assert screening_flow["difference"] == 40

    assert (
        screening_flow["interpretation"]
        == "INFORMATIONAL_ONLY"
    )

    assert (
        screening_flow["evidence"]["section"]
        == "methods"
    )
