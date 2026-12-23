import json
import csv
import sys
import time
import statistics

from pathlib import Path
from decimal import Decimal

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.numerical_reasoner import NumericalReasoner
from src.numerical_query_parser import execute_numerical_query

questions = [
    ("How many more parameters does EfficientNet-B7 have than EfficientNet-B0?", "60700000"),
    ("How many times as many parameters does EfficientNet-B7 have as EfficientNet-B0?", "12.45"),
    ("What is the top-1 accuracy improvement from EfficientNet-B0 to EfficientNet-B7?", "7.2"),
    ("What is the relative top-1 accuracy improvement from EfficientNet-B0 to EfficientNet-B7?", "9.34"),
    ("What is the difference in FLOPS between EfficientNet-B7 and EfficientNet-B0?", "36610000000"),
    ("Which EfficientNet variant has the highest top-1 accuracy under 20M parameters?", "EfficientNet-B4"),
    ("Which EfficientNet variant has the lowest FLOPS?", "EfficientNet-B0"),
    ("Which EfficientNet variant has the highest top-1 accuracy?", "EfficientNet-B7"),
    ("Which EfficientNet variant has the highest top-1 accuracy under 12M parameters?", "EfficientNet-B2"),
    ("Which EfficientNet variant has the highest top-1 accuracy at most 12M parameters?", "EfficientNet-B3"),
    ("Which EfficientNet variant has the highest top-1 accuracy under 1M parameters?", "ABSTAINED"),
    ("What is the top-1 accuracy improvement from EfficientNet-B0 to EfficientNet-B7 on my private dataset?", "UNSUPPORTED")
]

reasoner = NumericalReasoner(
    evidence_path=ROOT / "storage/table_evidence.json",
    pdf_directory=ROOT / "data/pdfs"
)

results = []

for question, expected in questions:

    started = time.perf_counter()

    result = execute_numerical_query(question, reasoner)

    latency = time.perf_counter() - started

    if result is None:
        actual = "UNSUPPORTED"
        calls = 0

    elif result["status"] == "ABSTAINED":
        actual = "ABSTAINED"
        calls = result["api_calls"]

    elif result["operation"] == "ranking":
        actual = result["winner"]["model"]
        calls = result["api_calls"]

    else:
        value = Decimal(result["result"])

        if result["operation"] in {"ratio", "relative_change"}:
            value = value.quantize(Decimal("0.01"))

        actual = str(value.normalize())
        calls = result["api_calls"]

    try:
        correct = Decimal(actual) == Decimal(expected)
    except Exception:
        correct = actual == expected

    results.append({
        "question": question,
        "expected": expected,
        "actual": actual,
        "correct": correct,
        "latency_seconds": round(latency, 6),
        "api_calls": calls
    })

    print(
        f"[{'PASS' if correct else 'FAIL'}] "
        f"{actual} | {latency:.4f}s"
    )

latencies = [r["latency_seconds"] for r in results]

summary = {
    "total_questions": len(results),
    "correct": sum(r["correct"] for r in results),
    "incorrect": sum(not r["correct"] for r in results),
    "expected_outcome_agreement": sum(
        r["correct"] for r in results
    ) / len(results),
    "mean_latency_seconds": statistics.mean(latencies),
    "median_latency_seconds": statistics.median(latencies),
    "min_latency_seconds": min(latencies),
    "max_latency_seconds": max(latencies),
    "total_api_calls": sum(r["api_calls"] for r in results),
    "scope": "Verified EfficientNet B0-B7 ImageNet Table 2",
    "limitation": (
        "Development benchmark using supported query templates. "
        "Not an independent general-purpose reasoning benchmark. "
        "Latency excludes HTTP and Streamlit overhead."
    )
}

output = ROOT / "evaluation/v3_results"
output.mkdir(parents=True, exist_ok=True)

(output / "numerical_benchmark_summary.json").write_text(
    json.dumps(summary, indent=2),
    encoding="utf-8"
)

with open(
    output / "numerical_benchmark.csv",
    "w", newline="", encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file, fieldnames=list(results[0].keys())
    )

    writer.writeheader()
    writer.writerows(results)

print("\n========== NUMERICAL BENCHMARK ==========")
print(json.dumps(summary, indent=2))

assert summary["incorrect"] == 0
assert summary["total_api_calls"] == 0
