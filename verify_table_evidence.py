import pymupdf

from decimal import Decimal

from src.table_evidence_store import (
    TableEvidenceStore,
    normalize_text
)

from src.numeric_normalizer import normalize_numeric


store = TableEvidenceStore(
    "storage/table_evidence.json"
)

integrity = store.validate_sources("data/pdfs")

passed = 0
failed = 0


for record in integrity["valid_records"]:

    source = record["source"]

    path = "data/pdfs/" + source["filename"]

    with pymupdf.open(path) as pdf:

        page = pdf[source["page_number"] - 1]

        model_bbox = pymupdf.Rect(
            source["identity_bbox"]
        )

        value_bbox = pymupdf.Rect(
            source["cell_bbox"]
        )

        model_text = normalize_text(
            page.get_text("text", clip=model_bbox)
        )

        value_text = normalize_text(
            page.get_text("text", clip=value_bbox)
        )

        model_matches = (
            model_text.casefold()
            == record["model"].casefold()
        )

        numeric = normalize_numeric(value_text)

        value_matches = (
            numeric["is_numeric"]
            and Decimal(numeric["value"])
            == Decimal(record["normalized_value"])
        )

        model_y = (
            model_bbox.y0 + model_bbox.y1
        ) / 2

        value_y = (
            value_bbox.y0 + value_bbox.y1
        ) / 2

        same_row = abs(model_y - value_y) <= 2.5

        valid = (
            model_matches
            and value_matches
            and same_row
        )

        if valid:
            passed += 1
        else:
            failed += 1

        print(
            record["model"],
            "|",
            record["metric"],
            "|",
            value_text,
            "|",
            "PASS" if valid else "FAIL"
        )

        if not valid:

            print("  Extracted model:", model_text)
            print("  Model matches:", model_matches)
            print("  Value matches:", value_matches)
            print("  Same row:", same_row)


print("\n========== PDF SOURCE AUDIT ==========")

print("Passed:", passed)
print("Failed:", failed)
print("Stale records:", integrity["stale_count"])

print("Total records:", len(store))

assert failed == 0
assert integrity["stale_count"] == 0
assert passed == len(store) == 32

print("\nPDF source audit: PASS")