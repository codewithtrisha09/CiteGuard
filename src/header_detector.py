
import re

from src.numeric_normalizer import normalize_numeric

from src.table_geometry import (
    group_words_into_rows,
    assign_words_to_columns,
    build_cell
)


DIMENSION_PATTERN = re.compile(
    r"^\d+\s*[x×]\s*\d+$",
    re.IGNORECASE
)


def is_data_value(text):

    text = text.strip()

    if not text:
        return False

    if normalize_numeric(text)["is_numeric"]:
        return True

    if DIMENSION_PATTERN.fullmatch(text):
        return True

    return False


def detect_header_lines(
    words,
    boundaries,
    row_tolerance=2.5,
    max_header_lines=4,
    min_numeric_ratio=0.4
):

    if max_header_lines < 1:
        raise ValueError("Invalid header limit.")

    if not 0 < min_numeric_ratio <= 1:
        raise ValueError("Invalid numeric ratio.")

    rows = group_words_into_rows(
        words,
        tolerance=row_tolerance
    )

    if len(rows) < 2:

        return {
            "header_lines": None,
            "method": "INSUFFICIENT_ROWS",
            "row_profiles": []
        }

    profiles = []

    for index, row in enumerate(rows):

        columns = assign_words_to_columns(
            row,
            boundaries
        )

        cells = [
            build_cell(column)["text"]
            for column in columns
        ]

        populated = [
            cell for cell in cells if cell
        ]

        numeric_count = sum(
            is_data_value(cell)
            for cell in populated
        )

        numeric_ratio = (
            numeric_count / len(populated)
            if populated else 0
        )

        profiles.append({
            "row_index": index,
            "cells": cells,
            "populated_columns": len(populated),
            "numeric_count": numeric_count,
            "numeric_ratio": numeric_ratio
        })

    limit = min(
        max_header_lines,
        len(profiles) - 2
    )

    for index in range(1, limit + 1):

        current = profiles[index]
        following = profiles[index + 1]

        if (
            current["numeric_ratio"]
            >= min_numeric_ratio

            and following["numeric_ratio"]
            >= min_numeric_ratio

            and current["populated_columns"] >= 2

            and following["populated_columns"] >= 2
        ):

            return {
                "header_lines": index,
                "method": "NUMERIC_TRANSITION",
                "row_profiles": profiles
            }

    return {
        "header_lines": None,
        "method": "UNCERTAIN",
        "row_profiles": profiles
    }
