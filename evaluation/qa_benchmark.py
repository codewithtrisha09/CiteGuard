 
import json
from pathlib import Path
from collections import Counter
from statistics import mean
 
 
DATASET_PATH = Path(
    "evaluation/test_dataset.json"
)
 
RESULTS_DIR = Path(
    "evaluation/results"
)
 
CHECKPOINT_PATH = (
    RESULTS_DIR / "qa_checkpoint.json"
)
 
 
def save_checkpoint(results):
 
    temporary = CHECKPOINT_PATH.with_suffix(".tmp")
 
    temporary.write_text(
        json.dumps(
            results,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )
 
    temporary.replace(CHECKPOINT_PATH)
 
 
def evaluate_qa(pipeline, limit=None):
 
    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )
 
    dataset = json.loads(
        DATASET_PATH.read_text()
    )
 
    if limit is not None:
        dataset = dataset[:limit]
 
    results = []
 
    if CHECKPOINT_PATH.exists():
 
        results = json.loads(
            CHECKPOINT_PATH.read_text()
        )
 
    completed = {
        r["id"] for r in results
        if r["actual_status"] != "ERROR"
    }
 
    print(
        f"Resuming with {len(completed)} "
        "completed questions."
    )
 
    for q in dataset:
 
        if q["id"] in completed:
            continue
 
        response = pipeline.answer(
            q["question"]
        )
 
        actual = response["status"]
        expected = q["expected_status"]
 
        citations = response["citations"]
 
        cited_sources = {
            c["filename"] for c in citations
        }
 
        expected_sources = set(
            q["expected_sources"]
        )
 
        retrieved_ids = {
            c["chunk_id"]
            for c in response["retrieved_chunks"]
        }
 
        valid_citation_ids = all(
            c["chunk_id"] in retrieved_ids
            for c in citations
        )
 
        source_coverage = None
 
        if expected_sources:
            source_coverage = len(
                cited_sources & expected_sources
            ) / len(expected_sources)
 
        record = {
            "id": q["id"],
            "category": q["category"],
            "question": q["question"],
            "expected_status": expected,
            "actual_status": actual,
            "status_match": actual == expected,
            "expected_answer": q["expected_answer"],
            "generated_answer": response["answer"],
            "expected_sources": sorted(expected_sources),
            "cited_sources": sorted(cited_sources),
            "citation_source_coverage": source_coverage,
            "citation_count": len(citations),
            "citation_ids_valid": valid_citation_ids,
            "citations": citations,
            "validation_errors": response["validation_errors"],
            "citation_repairs": response.get(
                "citation_repairs", []
            ),
            "verification": response["verification"],
            "latency_seconds": response["latency_seconds"],
            "usage": response["usage"],
            "retrieved_evidence": [
                {
                    "chunk_id": c["chunk_id"],
                    "filename": c["filename"],
                    "page_number": c["page_number"],
                    "section_title": c["section_title"]
                }
                for c in response["retrieved_chunks"]
            ],
            "human_answer_correct": None,
            "human_citation_correct": None
        }
 
        results = [
            r for r in results
            if r["id"] != q["id"]
        ]
 
        results.append(record)
 
        save_checkpoint(results)
 
        print(
            f"{q['id']} | "
            f"Expected: {expected} | "
            f"Actual: {actual} | "
            f"Time: {response['latency_seconds']}s"
        )
 
        if actual == "ERROR":
 
            print(response["answer"])
 
            print(
                "Evaluation stopped. "
                "Checkpoint saved."
            )
 
            break
 
    return sorted(
        results,
        key=lambda r: r["id"]
    )
 
 
def summarize(results):
 
    successful = [
        r for r in results
        if r["actual_status"] != "ERROR"
    ]
 
    if not successful:
        return {}
 
    total = len(successful)
 
    tp = sum(
        r["expected_status"] == "ABSTAINED"
        and r["actual_status"] == "ABSTAINED"
        for r in successful
    )
 
    fp = sum(
        r["expected_status"] != "ABSTAINED"
        and r["actual_status"] == "ABSTAINED"
        for r in successful
    )
 
    fn = sum(
        r["expected_status"] == "ABSTAINED"
        and r["actual_status"] != "ABSTAINED"
        for r in successful
    )
 
    precision = (
        tp / (tp + fp)
        if tp + fp else None
    )
 
    recall = (
        tp / (tp + fn)
        if tp + fn else None
    )
 
    answerable = [
        r for r in successful
        if r["expected_status"] == "SUPPORTED"
    ]
 
    cited = [
        r for r in successful
        if r["citation_count"] > 0
    ]
 
    summary = {
        "completed_questions": total,
        "api_errors": len(results) - total,
        "status_accuracy": mean(
            r["status_match"]
            for r in successful
        ),
        "abstention_precision": precision,
        "abstention_recall": recall,
        "false_abstentions": fp,
        "false_abstention_rate_answerable": (
            sum(
                r["actual_status"] == "ABSTAINED"
                for r in answerable
            ) / len(answerable)
            if answerable else None
        ),
        "citation_id_validity": (
            mean(
                r["citation_ids_valid"]
                for r in cited
            )
            if cited else None
        ),
        "average_latency_seconds": mean(
            r["latency_seconds"]
            for r in successful
        ),
        "total_api_calls": sum(
            r["usage"]["api_calls"]
            for r in results
        ),
        "total_input_tokens": sum(
            r["usage"]["input_tokens"]
            for r in results
        ),
        "total_output_tokens": sum(
            r["usage"]["output_tokens"]
            for r in results
        ),
        "status_distribution": dict(
            Counter(
                r["actual_status"]
                for r in successful
            )
        )
    }
 
    (RESULTS_DIR / "qa_summary.json").write_text(
        json.dumps(summary, indent=2)
    )
 
    return summary
