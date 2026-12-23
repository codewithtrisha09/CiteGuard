
import json
import unicodedata

from pathlib import Path
from decimal import Decimal


ROOT = Path(__file__).resolve().parent.parent

OUTPUT = ROOT / "evaluation/v3_results"


GOLD = {
    "EfficientNet-B0": ["77.1", "93.3", "5300000", "390000000"],
    "EfficientNet-B1": ["79.1", "94.4", "7800000", "700000000"],
    "EfficientNet-B2": ["80.1", "94.9", "9200000", "1000000000"],
    "EfficientNet-B3": ["81.6", "95.7", "12000000", "1800000000"],
    "EfficientNet-B4": ["82.9", "96.4", "19000000", "4200000000"],
    "EfficientNet-B5": ["83.6", "96.7", "30000000", "9900000000"],
    "EfficientNet-B6": ["84.0", "96.8", "43000000", "19000000000"],
    "EfficientNet-B7": ["84.3", "97.0", "66000000", "37000000000"]
}


def normalize_text(value):

    return unicodedata.normalize(
        "NFKC", str(value)
    ).strip()


def normalize_value(value):

    value = normalize_text(value)

    factors = {
        "M": Decimal("1000000"),
        "B": Decimal("1000000000"),
        "%": Decimal("1")
    }

    if value[-1:] in factors:

        return (
            Decimal(value[:-1])
            * factors[value[-1]]
        )

    return Decimal(value)


details = json.loads(
    (OUTPUT / "hybrid_table_details.json")
    .read_text(encoding="utf-8")
)


candidates = [
    item for item in details
    if item["filename"] == "EfficientNet_2019.pdf"
    and item["page_number"] == 6
    and item["status"] == "STRUCTURED_CANDIDATE"
]


assert len(candidates) == 1, (
    "Expected exactly one structured "
    "EfficientNet performance table."
)


table = candidates[0]["structured_table"]

headers = table["normalized_headers"]

metrics = [
    "Top-1 Acc.",
    "Top-5 Acc.",
    "Parameters",
    "FLOPS"
]

indices = [
    headers.index(metric)
    for metric in metrics
]


results = []


for model, expected_values in GOLD.items():

    matches = [
        (index, row)
        for index, row in enumerate(table["rows"])
        if normalize_text(row[0]) == model
    ]

    for metric, column, expected in zip(
        metrics, indices, expected_values
    ):

        actual = None
        bbox = None
        correct = False

        if len(matches) == 1:

            row_index, row = matches[0]

            actual = row[column]

            bbox = table["cells"][
                row_index
            ][column]["bbox"]

            try:

                correct = (
                    normalize_value(actual)
                    == Decimal(expected)
                )

            except Exception:

                correct = False

        results.append({
            "model": model,
            "metric": metric,
            "expected": expected,
            "actual": actual,
            "correct": correct,
            "filename": "EfficientNet_2019.pdf",
            "page_number": 6,
            "bbox": bbox
        })

        print(
            f"{model} | {metric} | "
            f"{actual} | "
            f"{'PASS' if correct else 'FAIL'}"
        )


correct_count = sum(
    item["correct"] for item in results
)

provenance_count = sum(
    item["bbox"] is not None
    for item in results
)


summary = {
    "models_evaluated": len(GOLD),
    "metrics_per_model": len(metrics),
    "total_reference_cells": len(results),
    "correct_cells": correct_count,
    "incorrect_cells": len(results) - correct_count,
    "reference_agreement": (
        correct_count / len(results)
    ),
    "cells_with_provenance": provenance_count,
    "provenance_coverage": (
        provenance_count / len(results)
    ),
    "scope": "EfficientNet Table 2, page 6",
    "limitation": (
        "Reference values require independent "
        "verification against the original PDF. "
        "Results do not represent corpus-wide accuracy."
    )
}


for filename, data in {
    "table_gold_summary.json": summary,
    "table_gold_details.json": results
}.items():

    (OUTPUT / filename).write_text(
        json.dumps(
            data,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )


print("\n========== REFERENCE EVALUATION ==========")

print(json.dumps(summary, indent=2))
