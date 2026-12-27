import json
from pathlib import Path
from statistics import mean

from guideline_knowledge_base import get_all_guidelines
from rag_engine import retrieve_guidelines

from evaluation.benchmark_retrieval import (
    TOP_K,
    calculate_retrieval_metrics,
)


THRESHOLDS = [0.50, 0.45]


POSITIVE_CASES = [
    (
        "Should the article title identify the study as a randomized trial?",
        ["CONSORT-1a"],
    ),
    (
        "What information belongs in the structured trial abstract?",
        ["CONSORT-1b"],
    ),
    (
        "Who provided financial support for the clinical trial?",
        ["CONSORT-5a"],
    ),
    (
        "How can researchers obtain the underlying trial dataset?",
        ["CONSORT-4"],
    ),
    (
        "State the research objectives and prespecified hypotheses.",
        ["STROBE-3"],
    ),
    (
        "Describe the key elements of the observational study design.",
        ["STROBE-4"],
    ),
    (
        "Should the study design be identified in the title or abstract?",
        ["STROBE-1a"],
    ),
    (
        "Provide the justification for the number of individuals enrolled.",
        ["STROBE-10"],
    ),
    (
        "Should the title identify the manuscript as a systematic review?",
        ["PRISMA-1"],
    ),
    (
        "What gap in the existing evidence motivated this review?",
        ["PRISMA-3"],
    ),
    (
        "Explicitly state the question and objectives addressed by the review.",
        ["PRISMA-4"],
    ),
    (
        "Explain how reviewers decided which records were eligible for selection.",
        ["PRISMA-8"],
    ),
    (
        "Describe the experimental groups and experimental units.",
        ["ARRIVE-1"],
    ),
    (
        "Justify the number of experimental animals used in each group.",
        ["ARRIVE-2"],
    ),
    (
        "Describe criteria for excluding animals or data from analysis.",
        ["ARRIVE-3"],
    ),
    (
        "What method generated the random allocation sequence for the animals?",
        ["ARRIVE-4"],
    ),
]


NEGATIVE_CASES = [
    (
        "What is the journal article processing charge?",
        "CONSORT-2",
    ),
    (
        "How do I reset my manuscript submission portal password?",
        "CONSORT-2",
    ),
    (
        "Which citation formatting style does this journal require?",
        "STROBE-3",
    ),
    (
        "What is the handling editor's email address?",
        "STROBE-3",
    ),
    (
        "When will the journal publish its next issue?",
        "PRISMA-1",
    ),
    (
        "What is the journal's postal correspondence address?",
        "PRISMA-1",
    ),
    (
        "What dimensions should the journal cover image have?",
        "ARRIVE-1",
    ),
    (
        "Where can I download the publisher's copyright transfer form?",
        "ARRIVE-1",
    ),
]


def retrieve_ids(query, frameworks, threshold):
    result = retrieve_guidelines(
        query=query,
        frameworks=frameworks,
        top_k=TOP_K,
        threshold=threshold,
    )

    status = str(result["status"]).upper()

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
            f"Retrieval execution failed: {result}"
        )

    return [
        item["guideline_id"]
        for item in result["results"]
    ]


def evaluate_threshold(threshold):
    knowledge_base = {
        item["guideline_id"]: item
        for item in get_all_guidelines()
    }

    positive_results = []
    negative_results = []

    for query, expected_ids in POSITIVE_CASES:
        frameworks = sorted({
            knowledge_base[guideline_id]["framework"]
            for guideline_id in expected_ids
        })

        retrieved_ids = retrieve_ids(
            query,
            frameworks,
            threshold,
        )

        metrics = calculate_retrieval_metrics(
            retrieved_ids,
            expected_ids,
        )

        positive_results.append({
            "query": query,
            "expected_ids": expected_ids,
            "retrieved_ids": retrieved_ids,
            **metrics,
        })

    for query, scope_id in NEGATIVE_CASES:
        framework = knowledge_base[scope_id]["framework"]

        retrieved_ids = retrieve_ids(
            query,
            [framework],
            threshold,
        )

        negative_results.append({
            "query": query,
            "framework": framework,
            "retrieved_ids": retrieved_ids,
            "false_retrieval": bool(retrieved_ids),
        })

    summary = {
        "threshold": threshold,
        "positive_cases": len(positive_results),
        "negative_cases": len(negative_results),

        "precision_at_3": mean(
            row["precision_at_3"]
            for row in positive_results
        ),

        "recall_at_3": mean(
            row["recall_at_3"]
            for row in positive_results
        ),

        "hit_rate_at_1": mean(
            row["hit_at_1"]
            for row in positive_results
        ),

        "mrr_at_3": mean(
            row["reciprocal_rank_at_3"]
            for row in positive_results
        ),

        "false_retrieval_rate": mean(
            row["false_retrieval"]
            for row in negative_results
        ),

        "negative_abstention_rate": mean(
            not row["false_retrieval"]
            for row in negative_results
        ),
    }

    return {
        "summary": summary,
        "positive_results": positive_results,
        "negative_results": negative_results,
    }


def main():
    reports = []

    print("\nHELD-OUT RAG VALIDATION BENCHMARK")
    print("=" * 70)

    for threshold in THRESHOLDS:
        result = evaluate_threshold(threshold)
        reports.append(result)

        summary = result["summary"]

        print(f"\nThreshold: {threshold}")
        print(f"Positive cases: {summary['positive_cases']}")
        print(f"Negative cases: {summary['negative_cases']}")
        print(f"Precision@3: {summary['precision_at_3']:.2%}")
        print(f"Recall@3: {summary['recall_at_3']:.2%}")
        print(f"Hit Rate@1: {summary['hit_rate_at_1']:.2%}")
        print(f"MRR@3: {summary['mrr_at_3']:.4f}")
        print(
            f"False retrieval rate: "
            f"{summary['false_retrieval_rate']:.2%}"
        )
        print(
            f"Negative abstention rate: "
            f"{summary['negative_abstention_rate']:.2%}"
        )
        print("-" * 70)

        for row in result["negative_results"]:
            if row["false_retrieval"]:
                print(f"Unexpected retrieval: {row['query']}")
                print(f"Retrieved: {row['retrieved_ids']}")

    report_path = Path(
        "evaluation/reports/retrieval_validation.json"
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
