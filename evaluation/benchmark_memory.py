import argparse
import io
import json
import os
import platform
import statistics
import subprocess
import sys

from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory


BENCHMARK_NAMES = [
    "small",
    "medium",
    "large"
]


def get_current_rss_mib():

    with open(
        "/proc/self/status",
        encoding="utf-8"
    ) as file:

        for line in file:

            if line.startswith("VmRSS:"):

                return int(
                    line.split()[1]
                ) / 1024

    raise RuntimeError(
        "Unable to measure process memory."
    )


def get_peak_rss_mib():

    import resource

    return (
        resource.getrusage(
            resource.RUSAGE_SELF
        ).ru_maxrss / 1024
    )


def measure_memory(name):

    with redirect_stdout(io.StringIO()):

        from evaluation.benchmark_performance import (
            BENCHMARK_SIZES,
            generate_synthetic_manuscript
        )

        from manuscript_checker import (
            analyze_manuscript
        )

        target_words = BENCHMARK_SIZES[name]

        manuscript = generate_synthetic_manuscript(
            target_words
        )

        with TemporaryDirectory() as directory:

            path = Path(directory) / f"{name}.txt"

            path.write_text(
                manuscript,
                encoding="utf-8"
            )

            rss_before = get_current_rss_mib()

            peak_before = get_peak_rss_mib()

            result = analyze_manuscript(
                str(path),
                enable_semantic=False,
                enable_rag=False,
                enable_llm=False,
                authorize_external_transmission=False
            )

            peak_after = get_peak_rss_mib()

            rss_after = get_current_rss_mib()

            if not result.get("manuscript_report"):

                raise RuntimeError(
                    "Manuscript analysis failed."
                )

    return {
        "benchmark": name,

        "actual_word_count": len(
            manuscript.split()
        ),

        "rss_before_mib": round(
            rss_before, 3
        ),

        "rss_after_mib": round(
            rss_after, 3
        ),

        "peak_before_mib": round(
            peak_before, 3
        ),

        "peak_after_mib": round(
            peak_after, 3
        ),

        "peak_growth_mib": round(
            max(
                0.0,
                peak_after - peak_before
            ),
            3
        )
    }


def run_isolated_benchmark(name):

    completed = subprocess.run(
        [
            sys.executable,
            "-m",
            "evaluation.benchmark_memory",
            "--worker",
            name
        ],
        capture_output=True,
        text=True
    )

    if completed.returncode != 0:

        raise RuntimeError(
            f"Memory benchmark failed:\n"
            f"{completed.stderr}"
        )

    return json.loads(completed.stdout)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--repetitions",
        type=int,
        default=3
    )

    parser.add_argument(
        "--worker",
        choices=BENCHMARK_NAMES
    )

    args = parser.parse_args()

    if not sys.platform.startswith("linux"):

        parser.error(
            "This memory benchmark requires Linux."
        )

    if args.repetitions < 1:

        parser.error(
            "At least one repetition is required."
        )

    if args.worker:

        print(
            json.dumps(
                measure_memory(args.worker)
            )
        )

        return

    report = {
        "benchmark_version": "1.0",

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
            "isolated_processes": True,
            "memory_unit": "MiB"
        },

        "benchmarks": []
    }

    print("\nMANUSCRIPT MEMORY USAGE BENCHMARK")

    print("=" * 70)

    for name in BENCHMARK_NAMES:

        samples = [
            run_isolated_benchmark(name)
            for _ in range(args.repetitions)
        ]

        result = {
            "benchmark": name,

            "actual_word_count": samples[0][
                "actual_word_count"
            ],

            "repetitions": args.repetitions,

            "median_rss_before_mib": round(
                statistics.median(
                    sample["rss_before_mib"]
                    for sample in samples
                ),
                3
            ),

            "median_peak_rss_mib": round(
                statistics.median(
                    sample["peak_after_mib"]
                    for sample in samples
                ),
                3
            ),

            "maximum_peak_rss_mib": max(
                sample["peak_after_mib"]
                for sample in samples
            ),

            "median_peak_growth_mib": round(
                statistics.median(
                    sample["peak_growth_mib"]
                    for sample in samples
                ),
                3
            ),

            "samples": samples
        }

        report["benchmarks"].append(result)

        print(f"\nBenchmark: {name}")

        print(
            f"Word count: "
            f"{result['actual_word_count']}"
        )

        print(
            f"Memory before analysis: "
            f"{result['median_rss_before_mib']:.3f} MiB"
        )

        print(
            f"Median peak memory: "
            f"{result['median_peak_rss_mib']:.3f} MiB"
        )

        print(
            f"Maximum peak memory: "
            f"{result['maximum_peak_rss_mib']:.3f} MiB"
        )

        print(
            f"Median peak memory growth: "
            f"{result['median_peak_growth_mib']:.3f} MiB"
        )

        print("-" * 70)

    output_path = Path(
        "evaluation/reports/memory_benchmark.json"
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print(f"\nReport saved to {output_path}")


if __name__ == "__main__":

    main()
