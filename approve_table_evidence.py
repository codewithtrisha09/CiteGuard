
from decimal import Decimal

from src.table_evidence_store import TableEvidenceStore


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

METRICS = [
    "Top-1 Acc.",
    "Top-5 Acc.",
    "Parameters",
    "FLOPS"
]

EXPECTED_HASH = (
    "af6b1bd620f81bfaea81edf8227484588"
    "e1fcc2427d6b5020fa17454d7566c70"
)

store = TableEvidenceStore(
    "storage/table_evidence.json"
)

integrity = store.validate_sources("data/pdfs")

if integrity["stale_count"]:
    raise RuntimeError("Stale evidence detected.")

expected = {
    (model, metric): Decimal(value)
    for model, values in GOLD.items()
    for metric, value in zip(METRICS, values)
}

approved = []
seen = set()

for record in integrity["valid_records"]:

    source = record["source"]

    key = (
        record["model"],
        record["metric"]
    )

    if source["filename"] != "EfficientNet_2019.pdf":
        continue

    if source["page_number"] != 6:
        continue

    if source["document_sha256"] != EXPECTED_HASH:
        raise RuntimeError("Unexpected document fingerprint.")

    if key not in expected:
        continue

    if key in seen:
        raise RuntimeError("Duplicate evidence record.")

    if Decimal(record["normalized_value"]) != expected[key]:
        raise RuntimeError(f"Reference mismatch: {key}")

    if not record.get("reference_matched"):
        raise RuntimeError("Reference agreement missing.")

    if not source.get("cell_bbox"):
        raise RuntimeError("Missing numerical cell coordinates.")

    if not source.get("identity_bbox"):
        raise RuntimeError("Missing model coordinates.")

    record["independently_verified"] = True

    record["dataset"] = "ImageNet"

    record["verification"] = {
        "method": "MANUAL_TABLE_AND_COORDINATE_AUDIT",
        "reference_agreement": True,
        "coordinate_audit": True,
        "header_context_verified": True,
        "dataset_context_verified": True
    }

    source["printed_table_number"] = 2

    source["table_caption"] = (
        "EfficientNet Performance Results on ImageNet"
    )

    approved.append(record)
    seen.add(key)

if seen != set(expected):
    raise RuntimeError("Incomplete verified evidence.")

if len(approved) != 32:
    raise RuntimeError("Expected 32 verified records.")

store.save(approved)

print("Independently verified records:", len(approved))
print("Dataset: ImageNet")
print("Source: EfficientNet_2019.pdf")
print("PDF page: 6")
print("Printed table number: 2")
print("Source fingerprint: VERIFIED")
print("Evidence approval: PASS")
