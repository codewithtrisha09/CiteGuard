
import json

from pathlib import Path

from src.table_evidence_store import (
    TableEvidenceStore,
    build_evidence_records
)


RESULTS = Path("evaluation/v3_results")


hybrid_details = json.loads(
    (RESULTS / "hybrid_table_details.json")
    .read_text(encoding="utf-8")
)


reference_details = json.loads(
    (RESULTS / "table_gold_details.json")
    .read_text(encoding="utf-8")
)


records = build_evidence_records(
    hybrid_details=hybrid_details,
    reference_details=reference_details,
    pdf_directory="data/pdfs"
)


store = TableEvidenceStore(
    "storage/table_evidence.json"
)

store.save(records)


print("Evidence records:", len(store))

print("\nEfficientNet-B0 evidence:")

for record in store.search(
    model="EfficientNet-B0"
):

    print(
        record["metric"],
        "|",
        record["raw_value"],
        "|",
        record["normalized_value"],
        "|",
        record["unit"]
    )


integrity = store.validate_sources(
    "data/pdfs"
)


print(
    "\nValid evidence:",
    integrity["valid_count"]
)

print(
    "Stale evidence:",
    integrity["stale_count"]
)


assert len(store) == 32

assert integrity["stale_count"] == 0

print("\nTable evidence store: PASS")
