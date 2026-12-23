
from pathlib import Path

import pymupdf


def detect_native_tables(pdf_path, page_number):

    pdf_path = Path(pdf_path)

    candidates = []

    with pymupdf.open(pdf_path) as pdf:

        if not 1 <= page_number <= len(pdf):

            raise ValueError("Invalid page number.")

        page = pdf[page_number - 1]

        finder = page.find_tables()

        for index, table in enumerate(
            finder.tables, start=1
        ):

            rows = table.extract()

            if not rows or len(rows) < 2:
                continue

            cells = []

            for native_row, values in zip(
                table.rows, rows
            ):

                row_cells = []

                for column_index, value in enumerate(
                    values
                ):

                    bbox = (
                        native_row.cells[column_index]
                        if column_index < len(native_row.cells)
                        else None
                    )

                    row_cells.append({
                        "text": value,
                        "bbox": (
                            list(bbox)
                            if bbox is not None
                            else None
                        ),
                        "column_index": column_index
                    })

                cells.append(row_cells)

            candidates.append({
                "filename": pdf_path.name,
                "page_number": page_number,
                "table_number": index,
                "bbox": list(table.bbox),
                "rows": rows,
                "cells": cells,
                "row_count": len(rows),
                "column_count": max(
                    map(len, rows)
                ),
                "method": "PYMUPDF_NATIVE"
            })

    return candidates


def intersection_area(first, second):

    x0 = max(first[0], second[0])
    y0 = max(first[1], second[1])

    x1 = min(first[2], second[2])
    y1 = min(first[3], second[3])

    return (
        max(0, x1 - x0)
        * max(0, y1 - y0)
    )


def bbox_area(bbox):

    return (
        max(0, bbox[2] - bbox[0])
        * max(0, bbox[3] - bbox[1])
    )


def find_expanded_region(
    original_bbox,
    candidates,
    min_coverage=0.90
):

    original_area = bbox_area(original_bbox)

    if original_area <= 0:

        raise ValueError("Invalid original region.")

    if not 0 < min_coverage <= 1:

        raise ValueError("Invalid coverage threshold.")

    matches = []

    for candidate in candidates:

        candidate_bbox = candidate["bbox"]

        coverage = (
            intersection_area(
                original_bbox,
                candidate_bbox
            )
            / original_area
        )

        if coverage >= min_coverage:

            matches.append({
                "candidate": candidate,
                "coverage": coverage,
                "area": bbox_area(candidate_bbox)
            })

    if not matches:
        return None

    # Prefer the smallest region that covers
    # the original candidate sufficiently.
    best = min(
        matches,
        key=lambda item: (
            item["area"],
            -item["coverage"]
        )
    )

    return best["candidate"]
