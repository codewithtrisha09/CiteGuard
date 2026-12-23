import csv
import json
import sys
import time

from pathlib import Path
from collections import Counter


ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT))


from src.hybrid_table_extractor import (
    extract_hybrid_table
)


OUTPUT = ROOT / "evaluation/v3_results"

OUTPUT.mkdir(parents=True, exist_ok=True)


records = json.loads(
    (ROOT / "data/processed/parsed_documents.json")
    .read_text(encoding="utf-8")
)

records = [
    record for record in records
    if record.get("content_type") == "table"
]


results = []
details = []

started = time.perf_counter()


for index, record in enumerate(records, 1):

    table_started = time.perf_counter()

    entry = {
        "filename": record["filename"],
        "page_number": record["page_number"],
        "table_number": record.get("table_number", 1),
        "status": "",
        "method": "",
        "native_region_found": False,
        "geometry_status": "",
        "original_rows": len(record["rows"]) - 1,
        "structured_rows": 0,
        "structured_columns": 0,
        "provenance_coverage": 0,
        "quality_issues": "",
        "latency_seconds": 0
    }

    try:

        result = extract_hybrid_table(
            ROOT / "data/pdfs" / record["filename"],
            record
        )

        details.append(result)

        quality = result.get("quality") or {}

        table = result.get("structured_table") or {}

        entry.update({
            "status": result["status"],
            "method": result["method"],
            "native_region_found": (
                result["native_region_found"]
            ),
            "geometry_status": (
                result["geometry_status"]
            ),
            "structured_rows": table.get(
                "row_count", 0
            ),
            "structured_columns": table.get(
                "column_count", 0
            ),
            "provenance_coverage": quality.get(
                "provenance_coverage", 0
            ),
            "quality_issues": "; ".join(
                quality.get("issues", [])
            )
        })

    except Exception as error:

        entry["status"] = "ERROR"

        entry["quality_issues"] = str(error)

    entry["latency_seconds"] = round(
        time.perf_counter() - table_started,
        4
    )

    results.append(entry)

    print(
        f"[{index:02d}/{len(records)}] "
        f"{entry['filename']} | "
        f"Page {entry['page_number']} | "
        f"{entry['status']} | "
        f"{entry['structured_rows']} rows | "
        f"{entry['latency_seconds']}s"
    )


distribution = Counter(
    entry["status"] for entry in results
)

geometry_distribution = Counter(
    entry["geometry_status"]
    for entry in results
)

accepted = [
    entry for entry in results
    if entry["status"] == "STRUCTURED_CANDIDATE"
]


summary = {
    "total_candidates": len(results),

    "status_distribution": dict(distribution),

    "geometry_status_distribution": dict(
        geometry_distribution
    ),

    "native_regions_found": sum(
        entry["native_region_found"]
        for entry in results
    ),

    "structured_candidates": len(accepted),

    "structured_candidate_rate": (
        len(accepted) / len(results)
        if results else 0
    ),

    "structured_data_rows": sum(
        entry["structured_rows"]
        for entry in accepted
    ),

    "structured_data_cells": sum(
        entry["structured_rows"]
        * entry["structured_columns"]
        for entry in accepted
    ),

    "baseline_geometry_completion_rate": (
        8 / 41
    ),

    "hybrid_geometry_completion_rate": (
        geometry_distribution["RECONSTRUCTED"]
        / len(results)
        if results else 0
    ),

    "total_runtime_seconds": round(
        time.perf_counter() - started,
        4
    ),

    "limitations": [
        "Structural validity is not extraction accuracy.",
        "Manual ground-truth verification is pending.",
        "Native fallback tables may contain merged cells.",
        "Original candidate regions may overlap.",
        "Numerical reasoning remains disabled."
    ]
}


if results:

    with open(
        OUTPUT / "hybrid_table_benchmark.csv",
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys())
        )

        writer.writeheader()
        writer.writerows(results)


artifacts = {
    "hybrid_table_details.json": details,
    "hybrid_table_summary.json": summary
}


for filename, data in artifacts.items():

    (OUTPUT / filename).write_text(
        json.dumps(
            data,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )


print("\n========== HYBRID BENCHMARK ==========\n")

print(json.dumps(summary, indent=2))

print("\nResults saved to:", OUTPUT)