import argparse
import io
import json
import os
import platform
import statistics
import time

from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from manuscript_checker import analyze_manuscript


BENCHMARK_SIZES = {
    "small": 1000,
    "medium": 5000,
    "large": 10000
}


def generate_synthetic_manuscript(target_words):

    introduction = (
        "This descriptive scientific study investigates "
        "patterns of observation and contextual variation. "
        "The research methodology emphasizes systematic "
        "documentation, reproducibility and transparent "
        "interpretation of scientific evidence."
    )

    methods = (
        "The research protocol incorporated standardized "
        "assessment procedures, documented observations "
        "and systematic data collection."
    )

    discussion = (
        "The findings should be interpreted in the context "
        "of the study design and methodological limitations. "
        "Further independent investigation is necessary "
        "to establish generalizability."
    )

    repeat_count = max(
        1,
        target_words // len(
            (
                introduction + " "
                + methods + " "
                + discussion
            ).split()
        )
    )

    return (
        "Abstract\n"
        "A descriptive scientific investigation.\n\n"

        "Introduction\n"
        + "\n".join(
            [introduction] * repeat_count
        )

        + "\n\nMethods\n"
        "A total of 100 participants were evaluated.\n"
        + "\n".join(
            [methods] * repeat_count
        )

        + "\n\nResults\n"
        "A total of 100 participants completed the study.\n"

        "Discussion\n"
        + "\n".join(
            [discussion] * repeat_count
        )

        + "\n\nData Availability\n"
        "This manuscript contains synthetic benchmark data."
    )


def run_single_analysis(manuscript_path):

    with redirect_stdout(io.StringIO()):

        start = time.perf_counter()

        result = analyze_manuscript(
            str(manuscript_path),
            enable_semantic=False,
            enable_rag=False,
            enable_llm=False,
            authorize_external_transmission=False
        )

        elapsed = time.perf_counter() - start

    if not result.get("manuscript_report"):

        raise RuntimeError(
            "Benchmark analysis did not generate a report."
        )

    return elapsed


def benchmark_manuscript(
    name,
    target_words,
    iterations=10,
    warmups=2
):

    manuscript = generate_synthetic_manuscript(
        target_words
    )

    durations = []

    with TemporaryDirectory() as directory:

        path = Path(directory) / f"{name}.txt"

        path.write_text(
            manuscript,
            encoding="utf-8"
        )

        for _ in range(warmups):

            run_single_analysis(path)

        for _ in range(iterations):

            durations.append(
                run_single_analysis(path)
            )

    return {
        "benchmark": name,
        "target_word_count": target_words,
        "actual_word_count": len(
            manuscript.split()
        ),
        "iterations": iterations,
        "warmup_iterations": warmups,
        "mean_seconds": round(
            statistics.mean(durations), 6
        ),
        "median_seconds": round(
            statistics.median(durations), 6
        ),
        "minimum_seconds": round(
            min(durations), 6
        ),
        "maximum_seconds": round(
            max(durations), 6
        ),
        "individual_durations_seconds": [
            round(value, 6)
            for value in durations
        ]
    }


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--iterations",
        type=int,
        default=10
    )

    parser.add_argument(
        "--warmups",
        type=int,
        default=2
    )

    args = parser.parse_args()

    if args.iterations < 1 or args.warmups < 0:

        parser.error(
            "Invalid benchmark configuration."
        )

    report = {
        "benchmark_version": "1.0",
        "application_version": "1.0.0",
        "timestamp_utc": datetime.now(
            timezone.utc
        ).isoformat(),

        "environment": {
            "python_version": platform.python_version(),
            "platform": platform.platform(),
            "cpu_count": os.cpu_count(),
            "git_commit": os.environ.get(
                "GITHUB_SHA"
            )
        },

        "configuration": {
            "semantic_enabled": False,
            "rag_enabled": False,
            "llm_enabled": False,
            "manuscript_type": "synthetic_txt"
        },

        "benchmarks": []
    }

    print("\nMANUSCRIPT PROCESSING PERFORMANCE BENCHMARK")
    print("=" * 70)

    for name, size in BENCHMARK_SIZES.items():

        result = benchmark_manuscript(
            name,
            size,
            iterations=args.iterations,
            warmups=args.warmups
        )

        report["benchmarks"].append(result)

        print(f"\nBenchmark: {name}")
        print(
            f"Word count: {result['actual_word_count']}"
        )
        print(
            f"Mean: {result['mean_seconds']:.6f} seconds"
        )
        print(
            f"Median: {result['median_seconds']:.6f} seconds"
        )
        print(
            f"Minimum: {result['minimum_seconds']:.6f} seconds"
        )
        print(
            f"Maximum: {result['maximum_seconds']:.6f} seconds"
        )

        print("-" * 70)

    output_path = Path(
        "evaluation/reports/performance_benchmark.json"
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print(f"\nBenchmark report saved to {output_path}")


if __name__ == "__main__":

    main()
