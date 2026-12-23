
from statistics import median

import pymupdf


def group_words_into_rows(words, tolerance=2.5):

    if tolerance <= 0:
        raise ValueError("Tolerance must be positive.")

    rows = []

    ordered = sorted(
        words,
        key=lambda w: (w[1], w[0])
    )

    for word in ordered:

        y = word[1]

        if rows:

            row_y = median(
                item[1] for item in rows[-1]
            )

            if abs(y - row_y) <= tolerance:

                rows[-1].append(word)

                continue

        rows.append([word])

    return [
        sorted(row, key=lambda w: w[0])
        for row in rows
    ]


def union_bbox(words):

    if not words:
        return None

    return [
        min(w[0] for w in words),
        min(w[1] for w in words),
        max(w[2] for w in words),
        max(w[3] for w in words)
    ]


def assign_words_to_columns(words, boundaries):

    if len(boundaries) < 2:
        raise ValueError("Invalid column boundaries.")

    if any(
        a >= b
        for a, b in zip(
            boundaries, boundaries[1:]
        )
    ):
        raise ValueError(
            "Column boundaries must be increasing."
        )

    columns = [
        [] for _ in range(len(boundaries) - 1)
    ]

    for word in words:

        center = (word[0] + word[2]) / 2

        for index in range(len(columns)):

            left = boundaries[index]
            right = boundaries[index + 1]

            if left <= center < right:

                columns[index].append(word)

                break

    return columns


def build_cell(words):

    ordered = sorted(
        words,
        key=lambda w: w[0]
    )

    return {
        "text": " ".join(
            w[4] for w in ordered
        ),
        "bbox": union_bbox(ordered),
        "word_count": len(ordered)
    }


def reconstruct_geometry(
    pdf_path,
    page_number,
    bbox,
    column_boundaries,
    header_lines=1,
    row_tolerance=2.5
):

    if header_lines < 1:
        raise ValueError(
            "At least one header line is required."
        )

    with pymupdf.open(pdf_path) as pdf:

        if not 1 <= page_number <= len(pdf):
            raise ValueError("Invalid page number.")

        page = pdf[page_number - 1]

        words = page.get_text(
            "words",
            clip=pymupdf.Rect(bbox)
        )

    grouped_rows = group_words_into_rows(
        words,
        tolerance=row_tolerance
    )

    if len(grouped_rows) <= header_lines:

        raise ValueError(
            "Insufficient table rows."
        )

    matrix = []

    for row in grouped_rows:

        columns = assign_words_to_columns(
            row,
            column_boundaries
        )

        matrix.append([
            build_cell(column)
            for column in columns
        ])

    column_count = len(column_boundaries) - 1

    headers = []

    for index in range(column_count):

        parts = [
            matrix[i][index]["text"]
            for i in range(header_lines)
            if matrix[i][index]["text"]
        ]

        headers.append(" ".join(parts))

    data_rows = matrix[header_lines:]

    return {
        "page_number": page_number,
        "bbox": list(bbox),
        "headers": headers,
        "rows": [
            [cell["text"] for cell in row]
            for row in data_rows
        ],
        "cells": data_rows,
        "row_count": len(data_rows),
        "column_count": column_count,
        "source_word_count": len(words),
        "method": "WORD_GEOMETRY"
    }
