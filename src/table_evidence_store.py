
import hashlib
import json
import unicodedata

from pathlib import Path

from src.numeric_normalizer import normalize_numeric


METRIC_UNITS = {
    "Top-1 Acc.": "percent",
    "Top-5 Acc.": "percent",
    "Parameters": "parameters",
    "FLOPS": "flops"
}


def normalize_text(value):

    return " ".join(
        unicodedata.normalize(
            "NFKC", str(value)
        ).split()
    )


def file_fingerprint(path):

    digest = hashlib.sha256()

    with open(path, "rb") as file:

        for block in iter(
            lambda: file.read(65536), b""
        ):

            digest.update(block)

    return digest.hexdigest()


def make_evidence_id(
    document_hash,
    page,
    table_number,
    row,
    column
):

    source = (
        f"{document_hash}|{page}|"
        f"{table_number}|{row}|{column}"
    )

    return "cell_" + hashlib.sha256(
        source.encode("utf-8")
    ).hexdigest()[:20]


def build_evidence_records(
    hybrid_details,
    reference_details,
    pdf_directory
):

    pdf_directory = Path(pdf_directory)

    reference_lookup = {
        (
            item["filename"],
            item["page_number"],
            item["model"],
            item["metric"]
        ): item
        for item in reference_details
        if item["correct"]
    }

    evidence = []
    seen = set()
    fingerprints = {}

    for item in hybrid_details:

        if item["status"] != "STRUCTURED_CANDIDATE":
            continue

        table = item["structured_table"]

        filename = item["filename"]
        page = item["page_number"]

        pdf_path = pdf_directory / filename

        if not pdf_path.is_file():
            continue

        if filename not in fingerprints:

            fingerprints[filename] = (
                file_fingerprint(pdf_path)
            )

        document_hash = fingerprints[filename]

        headers = table["normalized_headers"]

        for row_index, row in enumerate(
            table["rows"]
        ):

            model = normalize_text(row[0])

            for column_index, metric in enumerate(
                headers
            ):

                if metric not in METRIC_UNITS:
                    continue

                raw = row[column_index]

                numeric = normalize_numeric(raw)

                if not numeric["is_numeric"]:
                    continue

                reference = reference_lookup.get(
                    (filename, page, model, metric)
                )

                if reference is None:
                    continue

                # Prevent a stale reference result from
                # approving a different extracted value.
                from decimal import Decimal

                if Decimal(numeric["value"]) != Decimal(
                    reference["expected"]
                ):
                    continue

                cell = table["cells"][
                    row_index
                ][column_index]

                identity_cell = table["cells"][
                    row_index
                ][0]

                if not cell.get("bbox"):
                    continue

                if not identity_cell.get("bbox"):
                    continue

                key = (
                    document_hash,
                    page,
                    model,
                    metric
                )

                if key in seen:
                    continue

                seen.add(key)

                evidence.append({
                    "evidence_id": make_evidence_id(
                        document_hash,
                        page,
                        item["table_number"],
                        row_index,
                        column_index
                    ),
                    "model": model,
                    "metric": metric,
                    "raw_value": raw,
                    "normalized_value": numeric["value"],
                    "unit": METRIC_UNITS[metric],
                    "reference_matched": True,
                    "independently_verified": False,
                    "source": {
                        "filename": filename,
                        "document_sha256": document_hash,
                        "page_number": page,
                        "table_number": item["table_number"],
                        "row_index": row_index,
                        "column_index": column_index,
                        "cell_bbox": cell["bbox"],
                        "identity_bbox": identity_cell["bbox"]
                    }
                })

    return evidence


class TableEvidenceStore:

    def __init__(self, path):

        self.path = Path(path)
        self.records = []

        if self.path.exists():

            self.records = json.loads(
                self.path.read_text(
                    encoding="utf-8"
                )
            )

    def save(self, records):

        self.path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        temporary = self.path.with_suffix(".tmp")

        temporary.write_text(
            json.dumps(
                records,
                indent=2,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )

        temporary.replace(self.path)

        self.records = records

    def search(
        self,
        model=None,
        metric=None
    ):

        results = []

        for record in self.records:

            if model is not None:

                if normalize_text(
                    record["model"]
                ).casefold() != normalize_text(
                    model
                ).casefold():

                    continue

            if metric is not None:

                if record["metric"].casefold() != (
                    metric.casefold()
                ):

                    continue

            results.append(record)

        return results

    def validate_sources(self, pdf_directory):

        pdf_directory = Path(pdf_directory)

        valid = []
        stale = []
        fingerprints = {}

        for record in self.records:

            source = record["source"]

            filename = source["filename"]

            path = pdf_directory / filename

            if not path.is_file():

                stale.append(record)
                continue

            if filename not in fingerprints:

                fingerprints[filename] = (
                    file_fingerprint(path)
                )

            if fingerprints[filename] == (
                source["document_sha256"]
            ):

                valid.append(record)

            else:

                stale.append(record)

        return {
            "valid_records": valid,
            "stale_records": stale,
            "valid_count": len(valid),
            "stale_count": len(stale)
        }

    def __len__(self):

        return len(self.records)
