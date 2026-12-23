
import csv
import json
import sys
import time

from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT))


from src.automatic_table_reconstructor import (
    reconstruct_automatically
)

from src.numeric_normalizer import normalize_numeric


OUTPUT = ROOT / "evaluation/v3_results"

OUTPUT.mkdir(parents=True, exist_ok=True)


def count_numeric(rows):

    return sum(
        normalize_numeric(cell)["is_numeric"]
        for row in rows
        for cell in row
    )


def count_cells(rows):

    return sum(len(row) for row in rows)


def count_populated(rows):

    return sum(
        bool(str(cell).strip())
        for row in rows
        for cell in row
        if cell is not None
    )


records = json.loads(
    (ROOT / "data/processed/parsed_documents.json")
    .read_text(encoding="utf-8")
)

table_records = [
    record
    for record in records
    if record.get("content_type") == "table"
]

results = []
reconstructed_tables = []

benchmark_start = time.perf_counter()


for index, record in enumerate(table_records, 1):

    filename = record["filename"]

    page_number = record["page_number"]

    table_number = record.get("table_number", 1)

    original_rows = record["rows"][1:]

    started = time.perf_counter()

    entry = {
        "filename": filename,
        "page_number": page_number,
        "table_number": table_number,
        "original_rows": len(original_rows),
        "original_columns": len(record["rows"][0]),
        "original_cells": count_cells(original_rows),
        "original_numeric_cells": count_numeric(
            original_rows
        ),
        "reconstructed_rows": None,
        "reconstructed_columns": None,
        "reconstructed_cells": None,
        "reconstructed_numeric_cells": None,
        "populated_cells": None,
        "cells_with_bbox": None,
        "header_lines": None,
        "status": None,
        "reason": ""
    }

    try:

        result = reconstruct_automatically(
            pdf_path=ROOT / "data/pdfs" / filename,
            page_number=page_number,
            bbox=record["bbox"]
        )

        entry["status"] = result["status"]

        if result["status"] == "RECONSTRUCTED":

            rows = result["rows"]

            entry.update({
                "reconstructed_rows": len(rows),
                "reconstructed_columns": (
                    result["column_count"]
                ),
                "reconstructed_cells": count_cells(rows),
                "reconstructed_numeric_cells": (
                    count_numeric(rows)
                ),
                "populated_cells": count_populated(rows),
                "cells_with_bbox": sum(
                    cell["bbox"] is not None
                    for row in result["cells"]
                    for cell in row
                ),
                "header_lines": result["header_lines"]
            })

            result["filename"] = filename
            result["table_number"] = table_number

            result["section_title"] = record.get(
                "section_title", ""
            )

            reconstructed_tables.append(result)

        else:

            entry["reason"] = result.get(
                "reason", ""
            )

    except Exception as error:

        entry["status"] = "ERROR"
        entry["reason"] = str(error)

    entry["latency_seconds"] = round(
        time.perf_counter() - started, 4
    )

    results.append(entry)

    print(
        f"[{index:02d}/{len(table_records)}] "
        f"{filename} | "
        f"Page {page_number} | "
        f"Table {table_number} | "
        f"{entry['status']} | "
        f"Rows: {entry['original_rows']} -> "
        f"{entry['reconstructed_rows']} | "
        f"{entry['latency_seconds']}s"
    )


successful = [
    row for row in results
    if row["status"] == "RECONSTRUCTED"
]


summary = {
    "total_table_candidates": len(results),

    "status_distribution": dict(
        Counter(row["status"] for row in results)
    ),

    "reconstruction_completion_rate": (
        len(successful) / len(results)
        if results else 0
    ),

    "original_corpus": {
        "data_rows": sum(
            row["original_rows"]
            for row in results
        ),
        "data_cells": sum(
            row["original_cells"]
            for row in results
        ),
        "numeric_cells": sum(
            row["original_numeric_cells"]
            for row in results
        )
    },

    "matched_candidate_comparison": {
        "table_candidates": len(successful),

        "original_rows": sum(
            row["original_rows"]
            for row in successful
        ),

        "reconstructed_rows": sum(
            row["reconstructed_rows"]
            for row in successful
        ),

        "original_cells": sum(
            row["original_cells"]
            for row in successful
        ),

        "reconstructed_cells": sum(
            row["reconstructed_cells"]
            for row in successful
        ),

        "original_numeric_cells": sum(
            row["original_numeric_cells"]
            for row in successful
        ),

        "reconstructed_numeric_cells": sum(
            row["reconstructed_numeric_cells"]
            for row in successful
        ),

        "populated_cells": sum(
            row["populated_cells"]
            for row in successful
        ),

        "cells_with_bbox": sum(
            row["cells_with_bbox"]
            for row in successful
        )
    },

    "total_runtime_seconds": round(
        time.perf_counter() - benchmark_start,
        4
    ),

    "limitation": (
        "Reconstruction completion and cell counts "
        "do not establish extraction accuracy. "
        "Manual gold-standard verification is required."
    )
}


if results:

    with open(
        OUTPUT / "table_benchmark.csv",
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
    "table_benchmark_details.json": results,
    "table_benchmark_summary.json": summary,
    "reconstructed_tables.json": reconstructed_tables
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


print("\n========== BENCHMARK SUMMARY ==========\n")

print(json.dumps(summary, indent=2))

print("\nResults saved to:", OUTPUT)
