import argparse
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from manuscript_checker import analyze_manuscript
from evaluation.metrics import calculate_evaluation_metrics



from evaluation.validators import (
    parse_strict_validation,
    classify_randomized_mismatch,
    classify_screening_flow_mismatch
)


import csv
import json
import platform
import hashlib
import subprocess
from importlib.metadata import distributions
from datetime import datetime, timezone



# Locate evaluation files
BASE_DIR = Path(__file__).resolve().parent

CSV_PATH = BASE_DIR / "evaluation_cases.csv"
MANUSCRIPT_DIR = BASE_DIR / "manuscripts"


parser = argparse.ArgumentParser(
    description="Run manuscript evaluation cases"
)

parser.add_argument(
    "--csv",
    default=None,
    help="Optional path to a custom evaluation CSV file"
)

parser.add_argument(
    "--report-dir",
    type=Path,
    default=None,
    help="Optional output directory for evaluation reports"
)

args = parser.parse_args()

if args.csv is not None:
    CSV_PATH = Path(args.csv)


# Load evaluation labels
# Read and fingerprint the evaluation dataset
dataset_bytes = CSV_PATH.read_bytes()

dataset_sha256 = hashlib.sha256(
    dataset_bytes
).hexdigest()

cases = list(
    csv.DictReader(
        dataset_bytes.decode("utf-8").splitlines(
            keepends=True
        )
    )
)


print("Evaluation cases loaded:", len(cases))

failed_cases = []
evaluation_results = []
manuscript_fingerprints = {}
for case in cases:
    case_id = case["case_id"]
    expected = case["expected_result"]
    detector = case["detector"]


    manuscript_path = MANUSCRIPT_DIR / f"{case_id}.txt"
    print(
        f"DEBUG: {case_id} | "
        f"Path: {manuscript_path} | "
        f"Exists: {manuscript_path.exists()}",
        flush=True
    )

    if not manuscript_path.exists():
        manuscript_fingerprints[case_id] = None
        print(
            f"{case_id} | FAIL: Manuscript file missing",
            flush=True
        )
    
        failed_cases.append(case_id)
    
        evaluation_results.append({
            "case_id": case_id,
            "expected": expected,
            "actual": "FILE_MISSING",
            "raw_prediction": None,
            "status": "FAIL",
            "detector": detector
        })
    
        continue
    
    # Generate SHA-256 fingerprint for the manuscript
    manuscript_fingerprints[case_id] = hashlib.sha256(
        manuscript_path.read_bytes()
    ).hexdigest()
    result = analyze_manuscript(str(manuscript_path))
    

    comparisons = result[
        "sample_size_screening"
    ]["same_role_comparisons"]

    randomized_comparisons = [
        comparison
        for comparison in comparisons
        if comparison["role"] == "RANDOMIZED"
    ]
    
    

  

    if detector == "screening_flow":

        screening_flow = result[
            "sample_size_screening"
        ].get("screening_to_randomization")
        if case_id in [
            "EVAL_006",
            "EVAL_007",
            "EVAL_013",
            "EVAL_014",
            "EVAL_016"
        ]:
            print(
                f"DEBUG {case_id} screening_flow:",
                screening_flow,
                flush=True
            )



        if expected == "NOT_EVALUATED":

            expected_screened = None
            expected_randomized = None
            expected_difference = None

        else:

            expected_screened = int(
                case["expected_screened"]
            )

            expected_randomized = int(
                case["expected_randomized"]
            )

            expected_difference = int(
                case["expected_difference"]
            )

        mismatch = classify_screening_flow_mismatch(
            screening_flow,
            expected_screened=expected_screened,
            expected_randomized=expected_randomized,
            expected_difference=expected_difference,
            expected_result=expected
        )


        if mismatch is None:
            actual = expected
        else:
            actual = mismatch


    elif any(
        comparison["result"] == "POTENTIAL_DISCREPANCY"
        for comparison in randomized_comparisons
    ):
        actual = "POTENTIAL_DISCREPANCY"

    elif any(
        comparison["result"] == "CONSISTENT"
        for comparison in randomized_comparisons
    ):
        actual = "CONSISTENT"

    else:
        actual = "NOT_EVALUATED"

    
        # Preserve raw classification before evidence validation
    # Preserve raw classification before evidence validation
    raw_prediction = None

    if detector == "randomized_consistency":
        raw_prediction = actual

    elif detector == "screening_flow":
        if screening_flow is None:
            raw_prediction = "NOT_EVALUATED"
        else:
            raw_prediction = screening_flow.get("interpretation")
    # Validate randomized-count evidence when expected counts are provided
    if detector == "randomized_consistency":
    
        evidence_columns = {
            "abstract": "expected_abstract_count",
            "methods": "expected_methods_count",
            "results": "expected_results_count"
        }
    
        # Only validate evidence for cases with expected counts
        if any(case.get(column) for column in evidence_columns.values()):
    
            expected_sections = {
                section: [int(case[column])]
                for section, column in evidence_columns.items()
                if case.get(column)
            }
    
            
            
            
            strict_mode = parse_strict_validation(
                case["strict_validation"]
            )

            
            
            mismatch = classify_randomized_mismatch(
                randomized_comparisons,
                expected_sections,
                expected,
                strict=strict_mode
            )
            
            if mismatch is not None:
                actual = mismatch
            else:
                actual = expected





    status = "PASS" if actual == expected else "FAIL"
    if status == "FAIL":
        failed_cases.append(case_id)
    evaluation_results.append({
        "case_id": case_id,
        "expected": expected,
        "actual": actual,
        "raw_prediction": raw_prediction,
        "status": status,
        "detector": detector
    })

    print(
        f"{case_id} | Expected: {expected} | "
        f"Actual: {actual} | {status}",
        flush=True
    )

print("\n" + "=" * 85)
print("             MANUSCRIPT EVALUATION SUMMARY")
print("=" * 85)

print(
    f"{'Case ID':<12} "
    f"{'Expected':<25} "
    f"{'Actual':<25} "
    f"{'Status':<8}"
)

print("-" * 85)

for item in evaluation_results:
    print(
        f"{item['case_id']:<12} "
        f"{item['expected']:<25} "
        f"{item['actual']:<25} "
        f"{item['status']:<8}"
    )

print("-" * 85)

passed = sum(
    item["status"] == "PASS"
    for item in evaluation_results
)

total = len(evaluation_results)

pass_rate = (
    (passed / total) * 100
    if total > 0
    else 0.0
)

print(f"Total Evaluated: {total}")
print(f"Passed: {passed}")
print(f"Failed: {len(failed_cases)}")
print(f"Pass Rate: {pass_rate:.2f}%")

# Prepare classification inputs for evaluation metrics
expected_classifications = []
predicted_classifications = []
excluded_metric_cases = []

for item in evaluation_results:
    raw_prediction = item.get("raw_prediction")

    if raw_prediction is None:
        excluded_metric_cases.append(item["case_id"])
        continue

    expected_classifications.append(item["expected"])
    predicted_classifications.append(raw_prediction)
    
evaluation_metrics = calculate_evaluation_metrics(
    expected_classifications,
    predicted_classifications
)


# Display quantitative evaluation metrics
print("\nQUANTITATIVE EVALUATION METRICS")
print("-" * 85)

confusion = evaluation_metrics["confusion_matrix"]
performance = evaluation_metrics["performance"]
coverage = evaluation_metrics["coverage"]
abstention = evaluation_metrics["abstention"]
applicability = evaluation_metrics["applicability"]

print("\nCONFUSION MATRIX")
print(f"True Positives:  {confusion['TP']}")
print(f"True Negatives:  {confusion['TN']}")
print(f"False Positives: {confusion['FP']}")
print(f"False Negatives: {confusion['FN']}")
print(f"Abstentions:     {confusion['ABSTENTION']}")

print("\nCLASSIFICATION PERFORMANCE")
print(f"Precision: {performance['precision']:.2%}")
print(f"Recall:    {performance['recall']:.2%}")
print(f"F1-score:  {performance['f1_score']:.2%}")
print(f"Accuracy:  {performance['accuracy']:.2%}")

print("\nEVALUATION COVERAGE")
print(f"Total Metric Cases: {coverage['total_cases']}")
print(f"Evaluated Cases:    {coverage['evaluated_cases']}")
print(f"Abstained Cases:    {coverage['abstained_cases']}")
print(f"Coverage:           {coverage['coverage']:.2%}")
print(f"Abstention Rate:    {coverage['abstention_rate']:.2%}")
print("\nDETAILED ABSTENTION ANALYSIS")

print(
    f"Correct Abstentions: "
    f"{abstention['correct_abstentions']}"
)

print(
    f"Missed Positive Evaluations: "
    f"{abstention['missed_positive_evaluations']}"
)

print(
    f"Missed Negative Evaluations: "
    f"{abstention['missed_negative_evaluations']}"
)

print(
    f"Unexpected Evaluations: "
    f"{abstention['unexpected_evaluations']}"
)

print("\nAPPLICABILITY-AWARE EVALUATION")

print(
    f"Applicable Cases: "
    f"{applicability['applicable_cases']}"
)

print(
    f"Non-Applicable Cases: "
    f"{applicability['non_applicable_cases']}"
)

print(
    f"Evaluated Applicable Cases: "
    f"{applicability['evaluated_applicable_cases']}"
)

print(
    f"Missed Applicable Cases: "
    f"{applicability['missed_applicable_cases']}"
)

print(
    f"Correctly Abstained Cases: "
    f"{applicability['correctly_abstained_cases']}"
)

print(
    f"Unexpected Evaluations: "
    f"{applicability['unexpected_evaluations']}"
)

if applicability["applicable_cases"] > 0:
    print(
        f"Applicable Coverage: "
        f"{applicability['applicable_coverage']:.2%}"
    )
else:
    print("Applicable Coverage: N/A")

if applicability["non_applicable_cases"] > 0:
    print(
        f"Correct Abstention Rate: "
        f"{applicability['correct_abstention_rate']:.2%}"
    )
else:
    print("Correct Abstention Rate: N/A")
    
print(f"\nExcluded Metric Cases: {len(excluded_metric_cases)}")

if excluded_metric_cases:
    print(
        "Excluded Case IDs: "
        + ", ".join(excluded_metric_cases)
    )

print("-" * 85)

print("\nDETECTOR-WISE EVALUATION")

print("-" * 85)

detector_results = {}

for item in evaluation_results:
    detector = item["detector"]

    if detector not in detector_results:
        detector_results[detector] = {
            "total": 0,
            "passed": 0
        }

    detector_results[detector]["total"] += 1

    if item["status"] == "PASS":
        detector_results[detector]["passed"] += 1

detector_metrics_report = {}
# Calculate detector-wise quantitative metrics
print("\nDETECTOR-WISE QUANTITATIVE METRICS")
print("-" * 85)

for detector_name in sorted(detector_results):
    detector_expected = []
    detector_predicted = []
    detector_excluded = []

    for item in evaluation_results:
        if item["detector"] != detector_name:
            continue

        raw_prediction = item.get("raw_prediction")

        if raw_prediction is None:
            detector_excluded.append(item["case_id"])
            continue

        detector_expected.append(item["expected"])
        detector_predicted.append(raw_prediction)

    detector_metrics = calculate_evaluation_metrics(
        detector_expected,
        detector_predicted
    )
    detector_metrics_report[detector_name] = {
        "total_cases": detector_results[detector_name]["total"],
        "passed_cases": detector_results[detector_name]["passed"],
        "failed_cases": (
            detector_results[detector_name]["total"]
            - detector_results[detector_name]["passed"]
        ),
        "metrics": detector_metrics,
        "excluded_metric_cases": detector_excluded
    }

    confusion = detector_metrics["confusion_matrix"]
    performance = detector_metrics["performance"]
    coverage = detector_metrics["coverage"]
    abstention = detector_metrics["abstention"]
    applicability = detector_metrics["applicability"]

    print(f"\nDetector: {detector_name}")

    print(f"True Positives:  {confusion['TP']}")
    print(f"True Negatives:  {confusion['TN']}")
    print(f"False Positives: {confusion['FP']}")
    print(f"False Negatives: {confusion['FN']}")
    print(f"Abstentions:     {confusion['ABSTENTION']}")

    print(f"Precision: {performance['precision']:.2%}")
    print(f"Recall:    {performance['recall']:.2%}")
    print(f"F1-score:  {performance['f1_score']:.2%}")
    print(f"Accuracy:  {performance['accuracy']:.2%}")

    print(f"Total Metric Cases: {coverage['total_cases']}")
    print(f"Evaluated Cases:    {coverage['evaluated_cases']}")
    print(f"Abstained Cases:    {coverage['abstained_cases']}")
    print(f"Coverage:           {coverage['coverage']:.2%}")
    print(f"Abstention Rate:    {coverage['abstention_rate']:.2%}")

    print("\nDETAILED ABSTENTION ANALYSIS")

    print(
        f"Correct Abstentions: "
        f"{abstention['correct_abstentions']}"
    )

    print(
        f"Missed Positive Evaluations: "
        f"{abstention['missed_positive_evaluations']}"
    )

    print(
        f"Missed Negative Evaluations: "
        f"{abstention['missed_negative_evaluations']}"
    )

    print(
        f"Unexpected Evaluations: "
        f"{abstention['unexpected_evaluations']}"
    )

    print("\nAPPLICABILITY-AWARE EVALUATION")

    print(
        f"Applicable Cases: "
        f"{applicability['applicable_cases']}"
    )

    print(
        f"Non-Applicable Cases: "
        f"{applicability['non_applicable_cases']}"
    )

    print(
        f"Evaluated Applicable Cases: "
        f"{applicability['evaluated_applicable_cases']}"
    )

    print(
        f"Missed Applicable Cases: "
        f"{applicability['missed_applicable_cases']}"
    )

    print(
        f"Correctly Abstained Cases: "
        f"{applicability['correctly_abstained_cases']}"
    )

    print(
        f"Unexpected Evaluations: "
        f"{applicability['unexpected_evaluations']}"
    )

    if applicability["applicable_cases"] > 0:
        print(
            f"Applicable Coverage: "
            f"{applicability['applicable_coverage']:.2%}"
        )
    else:
        print("Applicable Coverage: N/A")

    if applicability["non_applicable_cases"] > 0:
        print(
            f"Correct Abstention Rate: "
            f"{applicability['correct_abstention_rate']:.2%}"
        )
    else:
        print("Correct Abstention Rate: N/A")


    print(f"Excluded Metric Cases: {len(detector_excluded)}")

    if detector_excluded:
        print(
            "Excluded Case IDs: "
            + ", ".join(detector_excluded)
        )

    print("-" * 85)

for detector, counts in detector_results.items():
    detector_pass_rate = (
        counts["passed"] / counts["total"]
    ) * 100

    print(
        f"{detector}: "
        f"{counts['passed']}/{counts['total']} passed "
        f"({detector_pass_rate:.2f}%)"
    )

print("=" * 85, flush=True)

# Retrieve the current Git commit identifier
def get_git_commit_sha():
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=True,
            timeout=10
        )

        commit_sha = result.stdout.strip()

        return commit_sha or None

    except (
        OSError,
        subprocess.SubprocessError
    ):
        return None


# Generate combined manuscript dataset fingerprint
manuscript_manifest = json.dumps(
    manuscript_fingerprints,
    sort_keys=True,
    separators=(",", ":"),
    ensure_ascii=False
)

manuscript_dataset_sha256 = hashlib.sha256(
    manuscript_manifest.encode("utf-8")
).hexdigest()

# Capture installed Python dependency versions
def get_dependency_versions():
    dependency_versions = {}

    for distribution in distributions():
        package_name = distribution.metadata.get("Name")
        package_version = distribution.version

        if package_name and package_version:
            dependency_versions[package_name] = (
                package_version
            )

    return dict(
        sorted(
            dependency_versions.items(),
            key=lambda item: item[0].lower()
        )
    )

# Capture Git working tree status
def get_git_working_tree_status():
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

        if result.stdout.strip():
            return "DIRTY"

        return "CLEAN"

    except (OSError, subprocess.SubprocessError):
        return "UNKNOWN"

# Capture evaluation reproducibility metadata
evaluation_metadata = {
    "report_schema_version": "1.0",
    "git_commit_sha": get_git_commit_sha(),
    "git_working_tree_status": get_git_working_tree_status(),
    "generated_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "python_version": platform.python_version(),
    "python_implementation": platform.python_implementation(),
    "dependency_versions": get_dependency_versions(),
    "operating_system": platform.system(),
    "operating_system_release": platform.release(),
    "machine_architecture": platform.machine(),
    "evaluation_dataset": CSV_PATH.name,
    "dataset_sha256": dataset_sha256,
    "manuscript_dataset_sha256": manuscript_dataset_sha256,
    "manuscript_fingerprints": manuscript_fingerprints,
    "manuscript_count": len(manuscript_fingerprints),
    "missing_manuscript_count": sum(
        fingerprint is None
        for fingerprint in manuscript_fingerprints.values()
    ),
    "dataset_case_count": len(cases),
    "detectors": sorted(detector_results.keys())
}

# Generate structured JSON evaluation report
evaluation_report = {
    "metadata": evaluation_metadata,
    "summary": {
        "total_cases": total,
        "passed_cases": passed,
        "failed_cases": len(failed_cases),
        "pass_rate": pass_rate / 100
    },
    "overall_metrics": evaluation_metrics,
    "detector_metrics": detector_metrics_report,
    "excluded_metric_cases": excluded_metric_cases,
    "failed_case_ids": failed_cases,
    "case_results": evaluation_results
}

REPORT_DIR = (
    args.report_dir
    if args.report_dir is not None
    else BASE_DIR / "reports"
)

REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

JSON_REPORT_PATH = REPORT_DIR / "evaluation_report.json"

with open(
    JSON_REPORT_PATH,
    "w",
    encoding="utf-8"
) as report_file:
    json.dump(
        evaluation_report,
        report_file,
        indent=4,
        ensure_ascii=False
    )

print(
    f"\nJSON evaluation report saved to: {JSON_REPORT_PATH}",
    flush=True
)
# Generate structured CSV evaluation report
CSV_REPORT_PATH = REPORT_DIR / "evaluation_report.csv"

csv_fieldnames = [
    "case_id",
    "detector",
    "expected",
    "raw_prediction",
    "actual",
    "status"
]

with open(
    CSV_REPORT_PATH,
    "w",
    encoding="utf-8",
    newline=""
) as report_file:

    writer = csv.DictWriter(
        report_file,
        fieldnames=csv_fieldnames
    )

    writer.writeheader()

    writer.writerows(evaluation_results)

print(
    f"\nCSV evaluation report saved to: {CSV_REPORT_PATH}",
    flush=True
)
if failed_cases:
    raise SystemExit(
        f"Evaluation failed for: {', '.join(failed_cases)}"
    )

print("All evaluated manuscripts passed.")
