
import hashlib
import json
import unicodedata

from src.numeric_normalizer import normalize_numeric


def clean_cell(value):

    if value is None:
        return ""

    return " ".join(
        unicodedata.normalize(
            "NFKC", str(value)
        ).split()
    )


def make_table_id(record):

    source = json.dumps(
        [
            record["filename"],
            record["page_number"],
            record.get("table_number", 1),
            record.get("rows", [])
        ],
        ensure_ascii=False
    )

    return "table_" + hashlib.sha256(
        source.encode("utf-8")
    ).hexdigest()[:16]


def reconstruct_table(record):

    if record.get("content_type") != "table":

        raise ValueError(
            "Expected a table record."
        )

    raw_rows = record.get("rows", [])

    if len(raw_rows) < 2:

        raise ValueError(
            "Table requires headers and data."
        )

    width = len(raw_rows[0])

    if width < 2:

        raise ValueError(
            "Table requires at least two columns."
        )

    if any(len(row) != width for row in raw_rows):

        raise ValueError(
            "Inconsistent table row widths."
        )

    headers = [
        clean_cell(value)
        for value in raw_rows[0]
    ]

    table_id = make_table_id(record)

    warnings = []

    if any(not header for header in headers):

        warnings.append("Missing column headers.")

    named_headers = [
        header.casefold()
        for header in headers
        if header
    ]

    if len(set(named_headers)) != len(named_headers):

        warnings.append("Duplicate column headers.")

    rows = []

    for row_index, raw_row in enumerate(
        raw_rows[1:], start=1
    ):

        cells = []

        for column_index, raw_value in enumerate(
            raw_row
        ):

            header = headers[column_index]

            text = clean_cell(raw_value)

            cells.append({
                "cell_id": (
                    f"{table_id}_"
                    f"r{row_index}_c{column_index}"
                ),
                "row_index": row_index,
                "column_index": column_index,
                "header": header,
                "text": text,
                "raw_value": raw_value,
                "numeric": normalize_numeric(
                    raw_value
                ),
                "source": {
                    "filename": record["filename"],
                    "page_number": record["page_number"],
                    "table_number": record.get(
                        "table_number", 1
                    ),
                    "table_bbox": record.get("bbox"),
                    "cell_bbox": None
                }
            })

        rows.append({
            "row_index": row_index,
            "label": clean_cell(raw_row[0]),
            "cells": cells
        })

    return {
        "table_id": table_id,
        "filename": record["filename"],
        "page_number": record["page_number"],
        "section_title": record.get(
            "section_title", ""
        ),
        "table_number": record.get(
            "table_number", 1
        ),
        "bbox": record.get("bbox"),
        "headers": headers,
        "rows": rows,
        "row_count": len(rows),
        "column_count": width,
        "warnings": warnings,
        "structure_valid": not warnings,
        "source_text": record.get("text", "")
    }


def reconstruct_tables(records):

    tables = []
    errors = []

    for record in records:

        if record.get("content_type") != "table":
            continue

        try:

            tables.append(
                reconstruct_table(record)
            )

        except ValueError as error:

            errors.append({
                "filename": record.get("filename"),
                "page_number": record.get("page_number"),
                "table_number": record.get("table_number"),
                "error": str(error)
            })

    return {
        "tables": tables,
        "errors": errors
    }
