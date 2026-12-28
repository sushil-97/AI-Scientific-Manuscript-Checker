import json
import math
import os
import platform
import statistics
import time

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

from evaluation.benchmark_performance import (
    generate_synthetic_manuscript,
)


BASE_URL = "http://127.0.0.1:8000"

TOTAL_REQUESTS = 30

CONCURRENCY_LEVELS = [1, 2, 4]

TARGET_WORDS = 5000


def wait_for_api():

    deadline = time.monotonic() + 60

    with httpx.Client(
        timeout=2,
        trust_env=False,
    ) as client:

        while time.monotonic() < deadline:

            try:

                response = client.get(
                    f"{BASE_URL}/health"
                )

                if (
                    response.status_code == 200
                    and response.json().get("status") == "ok"
                ):

                    return

            except httpx.HTTPError:

                pass

            time.sleep(1)

    raise RuntimeError(
        "API did not become available within 60 seconds."
    )


def perform_request(client, manuscript):

    start = time.perf_counter()

    response = client.post(
        "/v1/analyze",
        json={"text": manuscript},
    )

    response.raise_for_status()

    result = response.json()

    if (
        result.get("status") != "completed"
        or not isinstance(
            result.get("manuscript_report"),
            dict,
        )
    ):

        raise RuntimeError(
            "API returned an invalid analysis response."
        )

    return time.perf_counter() - start


def benchmark_concurrency(manuscript, concurrency):

    with httpx.Client(
        base_url=BASE_URL,
        timeout=60,
        trust_env=False,
        limits=httpx.Limits(
            max_connections=concurrency,
            max_keepalive_connections=concurrency,
        ),
    ) as client:

        with ThreadPoolExecutor(
            max_workers=concurrency
        ) as executor:

            # Warm-up requests, excluded from measurements.

            list(
                executor.map(
                    lambda _: perform_request(
                        client,
                        manuscript,
                    ),
                    range(max(2, concurrency)),
                )
            )

            start = time.perf_counter()

            durations = list(
                executor.map(
                    lambda _: perform_request(
                        client,
                        manuscript,
                    ),
                    range(TOTAL_REQUESTS),
                )
            )

            total_seconds = time.perf_counter() - start

    sorted_durations = sorted(durations)

    p95_index = (
        math.ceil(0.95 * len(sorted_durations)) - 1
    )

    return {
        "concurrency": concurrency,
        "total_requests": TOTAL_REQUESTS,
        "successful_requests": len(durations),
        "mean_seconds": statistics.mean(durations),
        "median_seconds": statistics.median(durations),
        "p95_seconds": sorted_durations[p95_index],
        "minimum_seconds": min(durations),
        "maximum_seconds": max(durations),
        "total_seconds": total_seconds,
        "requests_per_second": (
            len(durations) / total_seconds
        ),
    }


def main():

    wait_for_api()

    manuscript = generate_synthetic_manuscript(
        TARGET_WORDS
    )

    word_count = len(manuscript.split())

    results = []

    print("\nMANUSCRIPT REST API PERFORMANCE BENCHMARK")
    print("=" * 70)

    for concurrency in CONCURRENCY_LEVELS:

        result = benchmark_concurrency(
            manuscript,
            concurrency,
        )

        results.append(result)

        print(f"\nConcurrent clients: {concurrency}")
        print(f"Word count: {word_count}")
        print(f"Total requests: {TOTAL_REQUESTS}")
        print(
            f"Successful requests: "
            f"{result['successful_requests']}"
        )
        print(
            f"Mean latency: "
            f"{result['mean_seconds']:.6f} seconds"
        )
        print(
            f"Median latency: "
            f"{result['median_seconds']:.6f} seconds"
        )
        print(
            f"P95 latency: "
            f"{result['p95_seconds']:.6f} seconds"
        )
        print(
            f"Minimum latency: "
            f"{result['minimum_seconds']:.6f} seconds"
        )
        print(
            f"Maximum latency: "
            f"{result['maximum_seconds']:.6f} seconds"
        )
        print(
            f"Total processing time: "
            f"{result['total_seconds']:.6f} seconds"
        )
        print(
            f"Throughput: "
            f"{result['requests_per_second']:.2f} requests/second"
        )
        print("-" * 70)

    report = {
        "benchmark": "rest_api_performance",
        "endpoint": "/v1/analyze",
        "word_count": word_count,
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "visible_cpu_count": os.cpu_count(),
        "server_workers": int(
            os.environ.get("API_BENCHMARK_WORKERS", "1")
        ),
        "results": results,
    }

    report_path = Path(
        os.environ.get(
            "API_BENCHMARK_REPORT_PATH",
            "evaluation/reports/api_benchmark.json",
        )
    )

    report_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    report_path.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
