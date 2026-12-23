import sys
import json
import time

from pathlib import Path
from statistics import mean
from collections import defaultdict

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.lite_retriever import LiteRetriever
from src.expanded_lite_retriever import ExpandedLiteRetriever
from src.diverse_retriever import DiverseRetriever

CHUNKS = ROOT / "data/processed/chunks.json"
DATASET = ROOT / "evaluation/test_dataset.json"
OUTPUT = ROOT / "evaluation/v3_results/query_expansion"

OUTPUT.mkdir(parents=True, exist_ok=True)

dataset = json.loads(
    DATASET.read_text(encoding="utf-8")
)

questions = [
    q for q in dataset
    if q["expected_sources"]
    and q["expected_status"] == "SUPPORTED"
]

baseline = LiteRetriever(chunks_path=CHUNKS)
expanded = ExpandedLiteRetriever(chunks_path=CHUNKS)

configurations = {
    "BM25": baseline,
    "Expanded BM25 + RRF": expanded,
    "Diverse BM25": DiverseRetriever(baseline),
    "Diverse Expanded BM25": DiverseRetriever(expanded)
}

TOP_K = 5

summaries = []
details = []

for name, retriever in configurations.items():

    print("\n" + "=" * 65)
    print("Evaluating:", name)

    records = []
    category_scores = defaultdict(list)

    for q in questions:

        started = time.perf_counter()

        results = retriever.retrieve(
            q["question"],
            top_k=TOP_K,
            mode="sparse"
        )

        latency = time.perf_counter() - started

        expected = set(q["expected_sources"])

        retrieved = {
            r["filename"] for r in results
        }

        matched = expected & retrieved

        recall = len(matched) / len(expected)

        reciprocal_rank = next(
            (
                1 / rank
                for rank, result in enumerate(results, 1)
                if result["filename"] in expected
            ),
            0.0
        )

        record = {
            "id": q["id"],
            "question": q["question"],
            "category": q["category"],
            "configuration": name,
            "source_recall": recall,
            "source_hit": int(bool(matched)),
            "complete_source_hit": int(expected <= retrieved),
            "reciprocal_rank": reciprocal_rank,
            "latency_seconds": latency,
            "expected_sources": sorted(expected),
            "retrieved_sources": sorted(retrieved),
            "retrieved_evidence": [
                {
                    "chunk_id": r["chunk_id"],
                    "filename": r["filename"],
                    "page_number": r["page_number"],
                    "score": r["score"]
                }
                for r in results
            ]
        }

        records.append(record)
        details.append(record)

        category_scores[q["category"]].append(recall)

        print(
            f"{q['id']} | "
            f"Recall: {recall:.2f} | "
            f"Latency: {latency * 1000:.3f} ms"
        )

    summaries.append({
        "configuration": name,
        "questions": len(records),
        "top_k": TOP_K,
        "source_recall_at_5": mean(
            r["source_recall"] for r in records
        ),
        "source_hit_rate_at_5": mean(
            r["source_hit"] for r in records
        ),
        "complete_source_coverage": mean(
            r["complete_source_hit"] for r in records
        ),
        "source_mrr": mean(
            r["reciprocal_rank"] for r in records
        ),
        "mean_latency_ms": mean(
            r["latency_seconds"] for r in records
        ) * 1000,
        "category_recall": {
            category: mean(scores)
            for category, scores in category_scores.items()
        }
    })


def compare(before_name, after_name):

    before = {
        r["id"]: r
        for r in details
        if r["configuration"] == before_name
    }

    after = {
        r["id"]: r
        for r in details
        if r["configuration"] == after_name
    }

    improved = []
    regressed = []
    unchanged = []

    for question_id, old in before.items():

        new = after[question_id]

        change = {
            "id": question_id,
            "question": old["question"],
            "category": old["category"],
            "before": old["source_recall"],
            "after": new["source_recall"]
        }

        if new["source_recall"] > old["source_recall"]:
            improved.append(change)

        elif new["source_recall"] < old["source_recall"]:
            regressed.append(change)

        else:
            unchanged.append(change)

    return {
        "baseline": before_name,
        "candidate": after_name,
        "improved_questions": len(improved),
        "regressed_questions": len(regressed),
        "unchanged_questions": len(unchanged),
        "improvements": improved,
        "regressions": regressed
    }


comparisons = [
    compare("BM25", "Expanded BM25 + RRF"),
    compare("Diverse BM25", "Diverse Expanded BM25")
]

report = {
    "questions": len(questions),
    "configurations": len(configurations),
    "total_retrieval_experiments": len(details),
    "external_llm_calls": 0,
    "summaries": summaries,
    "comparisons": comparisons,
    "limitation": (
        "Source-level retrieval metrics do not establish "
        "exact passage relevance or answer correctness. "
        "This is a development-corpus regression benchmark."
    )
}

(OUTPUT / "summary.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8"
)

(OUTPUT / "details.json").write_text(
    json.dumps(details, indent=2),
    encoding="utf-8"
)

print("\n========== QUERY EXPANSION BENCHMARK ==========")
print(json.dumps(report, indent=2))

print("\nResults saved to:", OUTPUT)
