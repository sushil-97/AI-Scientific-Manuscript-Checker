import json
from pathlib import Path
from statistics import mean

from guideline_knowledge_base import get_all_guidelines
from rag_engine import retrieve_guidelines


TOP_K = 3

EVALUATION_CASES = [
    (
        "Where should the randomized trial registration number be reported?",
        ["CONSORT-2"],
    ),
    (
        "How can readers access the original trial protocol?",
        ["CONSORT-3"],
    ),
    (
        "Where can readers access the underlying trial data?",
        ["CONSORT-4"],
    ),
    (
        "Describe the locations and dates of participant recruitment.",
        ["STROBE-5"],
    ),
    (
        "Explain how observational study participants were selected.",
        ["STROBE-6a"],
    ),
    (
        "Explain how the observational study sample size was determined.",
        ["STROBE-10"],
    ),
    (
        "Describe the inclusion and exclusion criteria for the systematic review.",
        ["PRISMA-5"],
    ),
    (
        "Identify the databases and other information sources searched.",
        ["PRISMA-6"],
    ),
    (
        "Describe how studies were screened and selected.",
        ["PRISMA-8"],
    ),
    (
        "Explain how animals were randomly allocated to experimental groups.",
        ["ARRIVE-4"],
    ),
    (
        "Describe whether investigators were blinded to group allocation.",
        ["ARRIVE-5"],
    ),
    (
        "Identify the experimental outcomes that were measured.",
        ["ARRIVE-6"],
    ),
    (
        "Explain how the number of study participants or experimental animals was determined.",
        ["STROBE-10", "ARRIVE-2"],
    ),
    (
        "Explain why the systematic review was needed and what question it aimed to answer.",
        ["PRISMA-3", "PRISMA-4"],
    ),
]


def calculate_retrieval_metrics(retrieved_ids, expected_ids):
    retrieved_ids = retrieved_ids[:TOP_K]
    expected_ids = set(expected_ids)

    if not expected_ids:
        raise ValueError("Expected guideline IDs cannot be empty")

    if len(retrieved_ids) != len(set(retrieved_ids)):
        raise ValueError("Duplicate retrieved guideline IDs")

    relevant_hits = set(retrieved_ids) & expected_ids

    precision = len(relevant_hits) / TOP_K
    recall = len(relevant_hits) / len(expected_ids)

    hit_at_1 = int(
        bool(retrieved_ids)
        and retrieved_ids[0] in expected_ids
    )

    reciprocal_rank = 0.0

    for rank, guideline_id in enumerate(retrieved_ids, start=1):
        if guideline_id in expected_ids:
            reciprocal_rank = 1 / rank
            break

    return {
        "precision_at_3": precision,
        "recall_at_3": recall,
        "hit_at_1": hit_at_1,
        "reciprocal_rank_at_3": reciprocal_rank,
    }


def main():
    knowledge_base = {
        item["guideline_id"]: item
        for item in get_all_guidelines()
    }

    results = []

    print("\nRAG RETRIEVAL ACCURACY BENCHMARK")
    print("=" * 70)

    for index, (query, expected_ids) in enumerate(
        EVALUATION_CASES,
        start=1,
    ):
        for guideline_id in expected_ids:
            if guideline_id not in knowledge_base:
                raise ValueError(
                    f"Unknown evaluation guideline ID: {guideline_id}"
                )

        frameworks = sorted({
            knowledge_base[guideline_id]["framework"]
            for guideline_id in expected_ids
        })

        retrieval = retrieve_guidelines(
            query=query,
            frameworks=frameworks,
            top_k=TOP_K,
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

        case_result = {
            "case_id": f"RAG_EVAL_{index:03d}",
            "query": query,
            "frameworks": frameworks,
            "expected_ids": expected_ids,
            "retrieved_ids": retrieved_ids,
            "status": status,
            **metrics,
        }

        results.append(case_result)

        print(f"\nCase: RAG_EVAL_{index:03d}")
        print(f"Expected: {expected_ids}")
        print(f"Retrieved: {retrieved_ids}")
        print(f"Status: {status}")
        print(f"Precision@3: {metrics['precision_at_3']:.2%}")
        print(f"Recall@3: {metrics['recall_at_3']:.2%}")
        print("-" * 70)

    summary = {
        "total_cases": len(results),
        "knowledge_base_size": len(knowledge_base),
        "top_k": TOP_K,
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
    }

    print("\nRETRIEVAL PERFORMANCE SUMMARY")
    print("=" * 70)
    print(f"Total cases: {summary['total_cases']}")
    print(f"Knowledge base size: {summary['knowledge_base_size']}")
    print(f"Precision@3: {summary['precision_at_3']:.2%}")
    print(f"Recall@3: {summary['recall_at_3']:.2%}")
    print(f"Hit Rate@1: {summary['hit_rate_at_1']:.2%}")
    print(f"MRR@3: {summary['mrr_at_3']:.4f}")
    print(f"Coverage: {summary['retrieval_coverage']:.2%}")

    report_path = Path(
        "evaluation/reports/retrieval_benchmark.json"
    )

    report_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    report_path.write_text(
        json.dumps(
            {
                "summary": summary,
                "cases": results,
            },
            indent=4,
        ),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
