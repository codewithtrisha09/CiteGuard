 
import json

import time

from pathlib import Path

from collections import defaultdict

from statistics import mean
 
 
def evaluate_retrieval(retriever, top_k=5):
 
    dataset = json.loads(

        Path("evaluation/test_dataset.json").read_text()

    )
 
    questions = [

        q for q in dataset

        if q["expected_sources"]

        and q["expected_status"] == "SUPPORTED"

    ]
 
    modes = [

        "sparse",

        "dense",

        "hybrid",

        "hybrid_rerank"

    ]
 
    summaries = []

    details = []
 
    for mode in modes:
 
        recalls = []

        hits = []

        reciprocal_ranks = []

        complete_hits = []

        latencies = []
 
        category_scores = defaultdict(list)
 
        print(f"\nEvaluating: {mode}")
 
        for q in questions:
 
            start = time.perf_counter()
 
            results = retriever.retrieve(

                q["question"],

                top_k=top_k,

                mode=mode

            )
 
            latency = time.perf_counter() - start
 
            expected = set(q["expected_sources"])
 
            retrieved = {

                r["filename"] for r in results

            }
 
            matched = expected & retrieved
 
            recall = len(matched) / len(expected)
 
            hit = int(bool(matched))
 
            complete = int(expected <= retrieved)
 
            rr = next(

                (

                    1 / rank

                    for rank, r in enumerate(results, 1)

                    if r["filename"] in expected

                ),

                0.0

            )
 
            recalls.append(recall)

            hits.append(hit)

            complete_hits.append(complete)

            reciprocal_ranks.append(rr)

            latencies.append(latency)
 
            category_scores[q["category"]].append(recall)
 
            details.append({

                "id": q["id"],

                "question": q["question"],

                "category": q["category"],

                "mode": mode,

                "expected_sources": sorted(expected),

                "retrieved_sources": sorted(retrieved),

                "source_recall": recall,

                "reciprocal_rank": rr,

                "complete_source_hit": complete,

                "latency_seconds": latency,

                "retrieved_evidence": [

                    {

                        "filename": r["filename"],

                        "page_number": r["page_number"],

                        "chunk_id": r["chunk_id"],

                        "score": r["score"]

                    }

                    for r in results

                ]

            })
 
            print(

                f"{q['id']} | "

                f"Recall: {recall:.2f} | "

                f"Time: {latency:.2f}s"

            )
 
        summaries.append({

            "mode": mode,

            "questions": len(questions),

            "source_recall_at_k": mean(recalls),

            "source_hit_rate_at_k": mean(hits),

            "complete_source_coverage": mean(complete_hits),

            "source_mrr": mean(reciprocal_ranks),

            "average_latency_seconds": mean(latencies),

            "category_recall": {

                category: mean(scores)

                for category, scores in category_scores.items()

            }

        })
 
    output_dir = Path("evaluation/results")

    output_dir.mkdir(parents=True, exist_ok=True)
 
    (output_dir / "retrieval_summary.json").write_text(

        json.dumps(summaries, indent=2)

    )
 
    (output_dir / "retrieval_details.json").write_text(

        json.dumps(details, indent=2)

    )
 
    return summaries

