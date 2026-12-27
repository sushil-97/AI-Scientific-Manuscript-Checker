import json
import platform
import statistics
import tempfile
import textwrap
from pathlib import Path

import pymupdf
from docx import Document

from evaluation.benchmark_performance import (
    generate_synthetic_manuscript,
    run_single_analysis,
)


ITERATIONS = 10
WARMUP_RUNS = 2

BENCHMARK_SIZES = {
    "medium": 5000,
    "large": 10000,
}


def normalize_text(text):
    return " ".join(text.split())


def create_txt(path, text):
    path.write_text(text, encoding="utf-8")


def create_docx(path, text):
    document = Document()

    for line in text.splitlines():
        document.add_paragraph(line)

    document.save(str(path))

    extracted = "\n".join(
        paragraph.text
        for paragraph in Document(str(path)).paragraphs
    )

    if normalize_text(extracted) != normalize_text(text):
        raise ValueError("DOCX content mismatch")


def create_pdf(path, text):
    with pymupdf.open() as document:
        page = document.new_page()
        y = 50

        for paragraph in text.splitlines():
            lines = textwrap.wrap(
                paragraph,
                width=80,
                break_long_words=False,
                break_on_hyphens=False,
            ) or [""]

            for line in lines:
                if y > page.rect.height - 50:
                    page = document.new_page()
                    y = 50

                if line:
                    page.insert_text(
                        (50, y),
                        line,
                        fontsize=10,
                    )

                y += 14

        document.save(str(path))

    with pymupdf.open(str(path)) as document:
        extracted = "\n".join(
            page.get_text() for page in document
        )

    if normalize_text(extracted) != normalize_text(text):
        raise ValueError("PDF content mismatch")


def benchmark_format(path, word_count):
    for _ in range(WARMUP_RUNS):
        run_single_analysis(path)

    durations = [
        run_single_analysis(path)
        for _ in range(ITERATIONS)
    ]

    return {
        "format": path.suffix[1:].upper(),
        "word_count": word_count,
        "file_size_bytes": path.stat().st_size,
        "iterations": ITERATIONS,
        "mean_seconds": statistics.mean(durations),
        "median_seconds": statistics.median(durations),
        "minimum_seconds": min(durations),
        "maximum_seconds": max(durations),
    }


def main():
    results = []

    print("\nMANUSCRIPT FORMAT PERFORMANCE BENCHMARK")
    print("=" * 70)

    with tempfile.TemporaryDirectory() as directory:
        directory = Path(directory)

        for name, target_words in BENCHMARK_SIZES.items():
            text = generate_synthetic_manuscript(target_words)
            word_count = len(text.split())

            txt_path = directory / f"{name}.txt"
            docx_path = directory / f"{name}.docx"
            pdf_path = directory / f"{name}.pdf"

            create_txt(txt_path, text)
            create_docx(docx_path, text)
            create_pdf(pdf_path, text)

            for path in (txt_path, docx_path, pdf_path):
                result = benchmark_format(path, word_count)
                result["benchmark"] = name
                results.append(result)

                print(f"\nBenchmark: {name}")
                print(f"Format: {result['format']}")
                print(f"Word count: {word_count}")
                print(f"File size: {result['file_size_bytes']} bytes")
                print(f"Mean: {result['mean_seconds']:.6f} seconds")
                print(f"Median: {result['median_seconds']:.6f} seconds")
                print(f"Minimum: {result['minimum_seconds']:.6f} seconds")
                print(f"Maximum: {result['maximum_seconds']:.6f} seconds")
                print("-" * 70)

    report = {
        "benchmark": "multi_format_processing",
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "warmup_runs": WARMUP_RUNS,
        "results": results,
    }

    report_path = Path(
        "evaluation/reports/format_benchmark.json"
    )

    report_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    report_path.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8",
    )

    print(f"\nReport saved to: {report_path}")


if __name__ == "__main__":
    main()
