import sys
import json
import time
import unicodedata
import statistics

from pathlib import Path
from collections import Counter

import pymupdf
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

load_dotenv(ROOT / ".env")

from src.lite_retriever import LiteRetriever
from src.diverse_retriever import DiverseRetriever
from src.pipeline import CiteGuardPipeline

CORPUS = ROOT / "evaluation/conflict_corpus"
CHUNKS = ROOT / "evaluation/conflict_processed/chunks.json"
OUTPUT = ROOT / "evaluation/v3_results"

OUTPUT.mkdir(parents=True, exist_ok=True)

RESULT_PATH = OUTPUT / "conflict_benchmark_details.json"
SUMMARY_PATH = OUTPUT / "conflict_benchmark_summary.json"

cases = [
    {
        "id": "C01",
        "category": "TRUE_CONFLICT",
        "question": (
            "What top-1 accuracy does NeuroVision-X achieve "
            "on the SyntheticVision-100 test dataset using "
            "224x224 input resolution and single-crop evaluation?"
        ),
        "expected_status": ["CONFLICT"],
        "sources": [
            "Conflict_Study_A.pdf",
            "Conflict_Study_B.pdf"
        ],
        "values": ["85%", "91%"]
    },
    {
        "id": "C02",
        "category": "DIFFERENT_DATASETS",
        "question": (
            "Compare VisionAlpha's top-1 accuracy on "
            "SyntheticDataset-A and SyntheticDataset-B."
        ),
        "expected_status": ["SUPPORTED"],
        "sources": [
            "Dataset_Study_A.pdf",
            "Dataset_Study_B.pdf"
        ],
        "values": ["82%", "94%"]
    },
    {
        "id": "C03",
        "category": "DIFFERENT_METRICS",
        "question": (
            "What are VisionBeta's top-1 and top-5 "
            "accuracies on SyntheticVision-100?"
        ),
        "expected_status": ["SUPPORTED"],
        "sources": [
            "Metric_Study_A.pdf",
            "Metric_Study_B.pdf"
        ],
        "values": ["79%", "96%"]
    },
    {
        "id": "C04",
        "category": "SOURCE_AGREEMENT",
        "question": (
            "How many trainable parameters does VisionGamma "
            "contain according to both studies?"
        ),
        "expected_status": ["SUPPORTED"],
        "sources": [
            "Agreement_Study_A.pdf",
            "Agreement_Study_B.pdf"
        ],
        "values": ["12"]
    },
    {
        "id": "C05",
        "category": "MISSING_EVIDENCE",
        "question": (
            "How many trainable parameters does "
            "NeuroVision-X contain?"
        ),
        "expected_status": ["ABSTAINED"],
        "sources": [],
        "values": []
    },
    {
        "id": "C06",
        "category": "AMBIGUOUS_CONTEXT",
        "question": "What is VisionAlpha's accuracy?",
        "expected_status": ["AMBIGUOUS", "SUPPORTED"],
        "sources": [
            "Dataset_Study_A.pdf",
            "Dataset_Study_B.pdf"
        ],
        "values": ["82%", "94%"]
    }
]


def normalize(text):
    return " ".join(
        unicodedata.normalize(
            "NFKC", str(text)
        ).casefold().split()
    )


def audit_citation(citation):

    filename = citation.get("filename", "")
    page_number = citation.get("page_number")
    quote = citation.get("quote", "")

    path = CORPUS / filename

    if not path.is_file() or not quote.strip():
        return False

    if not isinstance(page_number, int):
        return False

    with pymupdf.open(path) as pdf:

        if not 1 <= page_number <= len(pdf):
            return False

        page_text = pdf[page_number - 1].get_text()

    return normalize(quote) in normalize(page_text)


def save_results(results):

    RESULT_PATH.write_text(
        json.dumps(
            results,
            indent=2,
            ensure_ascii=False,
            default=str
        ),
        encoding="utf-8"
    )


base_retriever = LiteRetriever(chunks_path=CHUNKS)

retriever = DiverseRetriever(base_retriever)

pipeline = CiteGuardPipeline(
    retriever=retriever,
    profile="lite"
)

# Do not attach the production verified table store.
pipeline.table_retriever = None

results = []

if RESULT_PATH.is_file():

    previous = json.loads(
        RESULT_PATH.read_text(encoding="utf-8")
    )

    # Resume completed cases; retry service errors.
    results = [
        item for item in previous
        if item.get("status") != "ERROR"
    ]

completed = {
    item["id"] for item in results
}

for case in cases:

    if case["id"] in completed:
        print("Skipping completed:", case["id"])
        continue

    print("\n" + "=" * 65)
    print(case["id"], case["category"])
    print("Question:", case["question"])

    started = time.perf_counter()

    try:

        response = pipeline.answer(case["question"])

    except Exception as error:

        response = {
            "status": "ERROR",
            "answer": str(error),
            "citations": []
        }

    latency = time.perf_counter() - started

    status = response.get("status", "ERROR")
    answer = response.get("answer", "")
    citations = response.get("citations", [])

    cited_sources = sorted({
        citation.get("filename", "")
        for citation in citations
    })

    citation_audit = [
        {
            "filename": citation.get("filename"),
            "page_number": citation.get("page_number"),
            "valid": audit_citation(citation)
        }
        for citation in citations
    ]

    status_correct = status in case["expected_status"]

    clarification = (
        case["id"] == "C06"
        and status == "AMBIGUOUS"
    )

    source_coverage = (
        None if clarification or not case["sources"]
        else set(case["sources"]).issubset(cited_sources)
    )

    values_preserved = (
        None if clarification or not case["values"]
        else all(
            normalize(value) in normalize(answer)
            for value in case["values"]
        )
    )

    citations_valid = (
        all(item["valid"] for item in citation_audit)
        if citations else None
    )

    requires_citations = status in {
        "SUPPORTED", "PARTIAL", "CONFLICT"
    }

    passed = (
        status_correct
        and source_coverage is not False
        and values_preserved is not False
        and citations_valid is not False
        and (not requires_citations or bool(citations))
    )

    item = {
        "id": case["id"],
        "category": case["category"],
        "question": case["question"],
        "expected_status": case["expected_status"],
        "status": status,
        "status_correct": status_correct,
        "answer": answer,
        "expected_sources": case["sources"],
        "cited_sources": cited_sources,
        "complete_source_coverage": source_coverage,
        "expected_values_preserved": values_preserved,
        "citation_audit": citation_audit,
        "citation_count": len(citations),
        "latency_seconds": round(latency, 6),
        "usage": response.get("usage", {}),
        "passed": passed
    }

    results.append(item)
    save_results(results)

    print("Status:", status)
    print("Answer:", answer)
    print("Source coverage:", source_coverage)
    print("Values preserved:", values_preserved)
    print("Citation audit:", citations_valid)
    print("Latency:", round(latency, 3), "seconds")
    print("Outcome:", "PASS" if passed else "FAIL")

    if status == "ERROR":
        print("Service error. Progress saved.")
        print("Rerun this script later to resume.")
        break


all_audits = [
    audit
    for item in results
    for audit in item["citation_audit"]
]

evaluated = [
    item for item in results
    if item["status"] != "ERROR"
]

summary = {
    "planned_cases": len(cases),
    "evaluated_cases": len(evaluated),
    "passed_cases": sum(item["passed"] for item in evaluated),
    "correct_statuses": sum(
        item["status_correct"] for item in evaluated
    ),
    "service_errors": sum(
        item["status"] == "ERROR" for item in results
    ),
    "status_distribution": dict(
        Counter(item["status"] for item in results)
    ),
    "true_conflicts_detected": sum(
        item["category"] == "TRUE_CONFLICT"
        and item["status"] == "CONFLICT"
        for item in evaluated
    ),
    "false_conflicts": sum(
        item["category"] != "TRUE_CONFLICT"
        and item["status"] == "CONFLICT"
        for item in evaluated
    ),
    "citations_audited": len(all_audits),
    "valid_citations": sum(
        item["valid"] for item in all_audits
    ),
    "mean_latency_seconds": (
        statistics.mean(
            item["latency_seconds"] for item in evaluated
        ) if evaluated else None
    ),
    "scope": "Eight isolated synthetic research PDFs",
    "limitation": (
        "Small controlled development benchmark. "
        "Quotation presence and expected-value matching "
        "do not establish complete semantic correctness."
    )
}

SUMMARY_PATH.write_text(
    json.dumps(summary, indent=2),
    encoding="utf-8"
)

print("\n========== CONFLICT BENCHMARK ==========")
print(json.dumps(summary, indent=2))
print("\nResults saved to:", OUTPUT)
