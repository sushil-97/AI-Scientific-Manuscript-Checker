import json
import time
from pathlib import Path

import faiss
import numpy as np

from sentence_transformers import SentenceTransformer

from guideline_knowledge_base import get_all_guidelines

from evaluation.benchmark_retrieval import EVALUATION_CASES


TOP_K = 3
REPEATS = 10
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def benchmark_search(vectors, queries):

    vectors = np.ascontiguousarray(
        vectors,
        dtype=np.float32,
    )

    faiss.omp_set_num_threads(1)

    start = time.perf_counter()

    index = faiss.IndexFlatIP(vectors.shape[1])

    index.add(vectors)

    index_build_seconds = time.perf_counter() - start

    def numpy_search(query):

        scores = vectors @ query

        candidates = np.argpartition(
            -scores,
            TOP_K - 1,
        )[:TOP_K]

        ids = candidates[
            np.argsort(-scores[candidates])
        ]

        return ids

    def faiss_search(query):

        _, ids = index.search(
            query.reshape(1, -1),
            TOP_K,
        )

        return ids[0]

    matches = []

    for query in queries:

        numpy_ids = numpy_search(query)
        faiss_ids = faiss_search(query)

        matches.append(
            set(numpy_ids) == set(faiss_ids)
        )

    timings = {
        "numpy": [],
        "faiss": [],
    }

    backends = [
        ("numpy", numpy_search),
        ("faiss", faiss_search),
    ]

    for iteration in range(REPEATS):

        order = (
            backends
            if iteration % 2 == 0
            else list(reversed(backends))
        )

        for query in queries:

            for name, search in order:

                start = time.perf_counter_ns()

                search(query)

                elapsed = (
                    time.perf_counter_ns() - start
                ) / 1000

                timings[name].append(elapsed)

    numpy_mean = float(
        np.mean(timings["numpy"])
    )

    faiss_mean = float(
        np.mean(timings["faiss"])
    )

    return {
        "vector_count": len(vectors),
        "embedding_dimension": vectors.shape[1],
        "top_k": TOP_K,
        "queries_per_backend": len(
            timings["numpy"]
        ),
        "numpy_mean_microseconds": numpy_mean,
        "faiss_mean_microseconds": faiss_mean,
        "numpy_p95_microseconds": float(
            np.percentile(timings["numpy"], 95)
        ),
        "faiss_p95_microseconds": float(
            np.percentile(timings["faiss"], 95)
        ),
        "faiss_speedup": numpy_mean / faiss_mean,
        "top_k_agreement": float(np.mean(matches)),
        "faiss_index_build_seconds": (
            index_build_seconds
        ),
    }


def main():

    model = SentenceTransformer(MODEL_NAME)

    guidelines = get_all_guidelines()

    guideline_texts = [
        (
            f"{item['framework']} "
            f"{item['topic']} "
            f"{item['recommendation']}"
        )
        for item in guidelines
    ]

    query_texts = [
        query
        for query, _ in EVALUATION_CASES
    ]

    vectors = model.encode(
        guideline_texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
    ).astype(np.float32)

    queries = model.encode(
        query_texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
    ).astype(np.float32)

    rng = np.random.default_rng(42)

    results = []

    print("\nVECTOR SEARCH PERFORMANCE BENCHMARK")
    print("=" * 70)

    for target_size in [len(vectors), 1000, 10000]:

        if target_size < len(vectors):

            continue

        extra_count = target_size - len(vectors)

        if extra_count:

            synthetic = rng.standard_normal(
                (extra_count, vectors.shape[1]),
                dtype=np.float32,
            )

            synthetic /= np.linalg.norm(
                synthetic,
                axis=1,
                keepdims=True,
            )

            dataset = np.vstack([
                vectors,
                synthetic,
            ])

        else:

            dataset = vectors

        result = benchmark_search(
            dataset,
            queries,
        )

        result["synthetic_vectors"] = extra_count

        results.append(result)

        print(f"\nVector count: {target_size}")
        print(f"Synthetic vectors: {extra_count}")
        print(
            f"Embedding dimension: "
            f"{result['embedding_dimension']}"
        )
        print(
            f"NumPy mean: "
            f"{result['numpy_mean_microseconds']:.3f} microseconds"
        )
        print(
            f"FAISS mean: "
            f"{result['faiss_mean_microseconds']:.3f} microseconds"
        )
        print(
            f"NumPy P95: "
            f"{result['numpy_p95_microseconds']:.3f} microseconds"
        )
        print(
            f"FAISS P95: "
            f"{result['faiss_p95_microseconds']:.3f} microseconds"
        )
        print(
            f"FAISS speedup: "
            f"{result['faiss_speedup']:.2f}x"
        )
        print(
            f"Top-K agreement: "
            f"{result['top_k_agreement']:.2%}"
        )
        print("-" * 70)

    report_path = Path(
        "evaluation/reports/vector_search_benchmark.json"
    )

    report_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    report_path.write_text(
        json.dumps(results, indent=4),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
