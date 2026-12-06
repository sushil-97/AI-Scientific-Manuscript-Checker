
from pathlib import Path

from manuscript_checker import analyze_manuscript


def test_screening_flow_with_intermediate_eligibility():

    project_root = Path(__file__).resolve().parents[1]

    manuscript_path = (
        project_root
        / "evaluation"
        / "manuscripts"
        / "EVAL_013.txt"
    )

    result = analyze_manuscript(str(manuscript_path))

    screening_flow = result[
        "sample_size_screening"
    ].get("screening_to_randomization")

    assert screening_flow is not None

    assert screening_flow["screened"] == 150

    assert screening_flow["randomized"] == 100

    assert screening_flow["difference"] == 50

    assert (
        screening_flow["interpretation"]
        == "INFORMATIONAL_ONLY"
    )
