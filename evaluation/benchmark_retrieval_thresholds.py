import json
from pathlib import Path
from statistics import mean

from guideline_knowledge_base import get_all_guidelines
from rag_engine import retrieve_guidelines

from evaluation.benchmark_retrieval import (
    EVALUATION_CASES,
    TOP_K,
    calculate_retrieval_metrics,
)


THRESHOLDS = [
    None,
    0.15,
    0.25,
    0.35,
    0.45,
    0.55,
]


def evaluate_threshold(threshold):
    knowledge_base = {
        item["guideline_id"]: item
        for item in get_all_guidelines()
    }

    results = []
    actual_threshold = threshold

    for index, (query, expected_ids) in enumerate(
        EVALUATION_CASES,
        start=1,
    ):
        frameworks = sorted({
            knowledge_base[guideline_id]["framework"]
            for guideline_id in expected_ids
        })

        options = {
            "query": query,
            "frameworks": frameworks,
            "top_k": TOP_K,
        }

        if threshold is not None:
            options["threshold"] = threshold

        retrieval = retrieve_guidelines(**options)

        actual_threshold = retrieval.get(
            "similarity_threshold",
            threshold,
        )

        status = str(retrieval["status"]).upper()

        if any(
            token in status
            for token in (
                "ERROR",
                "FAILED",
                "UNAVAILABLE",
                "INVALID",
                "DISABLED",
            )
        ):
            raise RuntimeError(
                f"Retrieval execution failed: {retrieval}"
            )

        retrieved_ids = [
            item["guideline_id"]
            for item in retrieval["results"]
        ]

        metrics = calculate_retrieval_metrics(
            retrieved_ids,
            expected_ids,
        )

        missing_ids = sorted(
            set(expected_ids) - set(retrieved_ids)
        )

        results.append({
            "case_id": f"RAG_EVAL_{index:03d}",
            "expected_ids": expected_ids,
            "retrieved_ids": retrieved_ids,
            "missing_ids": missing_ids,
            **metrics,
        })

    return {
        "configuration": (
            "default" if threshold is None else "candidate"
        ),
        "threshold": actual_threshold,
        "total_cases": len(results),
        "precision_at_3": mean(
            row["precision_at_3"] for row in results
        ),
        "recall_at_3": mean(
            row["recall_at_3"] for row in results
        ),
        "hit_rate_at_1": mean(
            row["hit_at_1"] for row in results
        ),
        "mrr_at_3": mean(
            row["reciprocal_rank_at_3"] for row in results
        ),
        "retrieval_coverage": mean(
            bool(row["retrieved_ids"])
            for row in results
        ),
        "mean_retrieved_count": mean(
            len(row["retrieved_ids"])
            for row in results
        ),
        "cases": results,
    }


def main():
    reports = []

    print("\nRAG SIMILARITY THRESHOLD BENCHMARK")
    print("=" * 70)

    for threshold in THRESHOLDS:
        result = evaluate_threshold(threshold)
        reports.append(result)

        print(f"\nConfiguration: {result['configuration']}")
        print(f"Threshold: {result['threshold']}")
        print(f"Precision@3: {result['precision_at_3']:.2%}")
        print(f"Recall@3: {result['recall_at_3']:.2%}")
        print(f"Hit Rate@1: {result['hit_rate_at_1']:.2%}")
        print(f"MRR@3: {result['mrr_at_3']:.4f}")
        print(f"Coverage: {result['retrieval_coverage']:.2%}")
        print(
            f"Mean retrieved count: "
            f"{result['mean_retrieved_count']:.2f}"
        )

        for case in result["cases"]:
            if case["missing_ids"]:
                print(
                    f"Missed {case['case_id']}: "
                    f"{case['missing_ids']}"
                )

        print("-" * 70)

    report_path = Path(
        "evaluation/reports/retrieval_threshold_benchmark.json"
    )

    report_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    report_path.write_text(
        json.dumps(reports, indent=4),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
