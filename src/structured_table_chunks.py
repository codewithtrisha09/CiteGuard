
import hashlib

from collections import defaultdict

from src.table_evidence_store import normalize_text


METRIC_ORDER = [
    "Top-1 Acc.",
    "Top-5 Acc.",
    "Parameters",
    "FLOPS"
]


def build_structured_chunks(records):

    groups = defaultdict(list)

    for record in records:

        if not record.get("independently_verified"):
            continue

        if not record.get("reference_matched"):
            continue

        if record.get("dataset") != "ImageNet":
            continue

        source = record["source"]

        if not source.get("cell_bbox"):
            continue

        if not source.get("identity_bbox"):
            continue

        key = (
            source["document_sha256"],
            source["filename"],
            source["page_number"],
            source["printed_table_number"],
            record["model"],
            record["dataset"]
        )

        groups[key].append(record)

    chunks = []

    for key, evidence in groups.items():

        (
            document_hash,
            filename,
            page_number,
            table_number,
            model,
            dataset
        ) = key

        metrics = defaultdict(list)

        for record in evidence:

            metrics[record["metric"]].append(record)

        # Do not silently resolve duplicate values.
        if any(
            len(values) != 1
            for values in metrics.values()
        ):
            continue

        ordered = [
            metrics[metric][0]
            for metric in METRIC_ORDER
            if metric in metrics
        ]

        if not ordered:
            continue

        lines = [
            f"Model: {model}",
            f"Dataset: {dataset}"
        ]

        boxes = [
            ordered[0]["source"]["identity_bbox"]
        ]

        for record in ordered:

            lines.append(
                f"{record['metric']}: "
                f"{record['raw_value']}"
            )

            boxes.append(
                record["source"]["cell_bbox"]
            )

        text = "\n".join(lines)

        identity = "|".join(
            str(value) for value in key
        )

        identity += "|" + "|".join(
            record["evidence_id"]
            for record in ordered
        )

        chunk_id = "structured_" + hashlib.sha256(
            identity.encode("utf-8")
        ).hexdigest()[:20]

        chunks.append({
            "chunk_id": chunk_id,
            "filename": filename,
            "page_number": page_number,
            "section_title": (
                f"Table {table_number}: "
                "EfficientNet Performance "
                "Results on ImageNet"
            ),
            "content_type": "table",
            "text": text,
            "word_count": len(text.split()),
            "bounding_boxes": boxes,
            "structured_evidence": True,
            "independently_verified": True,
            "verbatim_pdf_text": False,
            "dataset": dataset,
            "model": model,
            "document_sha256": document_hash,
            "evidence_ids": [
                record["evidence_id"]
                for record in ordered
            ],
            "table_number": table_number,
            "source_cells": ordered
        })

    return chunks
