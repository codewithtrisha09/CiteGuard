from src.table_quality import (
    normalize_text,
    normalize_headers,
    assess_table_quality,
    is_metric_value
)


def sample_table():

    return {
        "headers": [
            "Model",
            "Top-1 Acc.",
            "#Params"
        ],
        "rows": [
            ["EfficientNet-B0", "77.1%", "5.3M"]
        ],
        "cells": [
            [
                {
                    "text": value,
                    "bbox": [i * 10, 0, i * 10 + 8, 8]
                }
                for i, value in enumerate(
                    ["EfficientNet-B0", "77.1%", "5.3M"]
                )
            ]
        ]
    }


def test_ligature_normalization():

    assert normalize_text(
        "EfﬁcientNet"
    ) == "EfficientNet"


def test_duplicate_ratio_resolution():

    result = normalize_headers([
        "#Params",
        "Ratio-to-EfficientNet",
        "#FLOPs",
        "Ratio-to-EfficientNet"
    ])

    assert result == [
        "Parameters",
        "Parameters Ratio-to-EfficientNet",
        "FLOPS",
        "FLOPS Ratio-to-EfficientNet"
    ]


def test_valid_table():

    result = assess_table_quality(sample_table())

    assert result["status"] == "STRUCTURALLY_VALID"


def test_missing_identity_header():

    table = sample_table()
    table["headers"][0] = "Unknown"

    assert assess_table_quality(table)[
        "status"
    ] == "REVIEW_REQUIRED"


def test_missing_row_identity():

    table = sample_table()
    table["rows"][0][0] = ""

    assert assess_table_quality(table)[
        "status"
    ] == "REVIEW_REQUIRED"


def test_invalid_metric():

    table = sample_table()
    table["rows"][0][1] = "Unknown text"

    assert assess_table_quality(table)[
        "invalid_metrics"
    ]


def test_missing_provenance():

    table = sample_table()
    table["cells"][0][1]["bbox"] = None

    assert assess_table_quality(table)[
        "status"
    ] == "REVIEW_REQUIRED"


def test_inconsistent_row_width():

    table = sample_table()
    table["rows"][0].pop()

    assert assess_table_quality(table)[
        "status"
    ] == "REVIEW_REQUIRED"


def test_ratio_value():

    assert is_metric_value("8.4x")


def test_missing_metric_value():

    assert is_metric_value("-")


def test_duplicate_headers():

    table = sample_table()
    table["headers"][2] = "Top-1 Acc."

    assert assess_table_quality(table)[
        "status"
    ] == "REVIEW_REQUIRED"


def test_provenance_text_mismatch():

    table = sample_table()
    table["cells"][0][1]["text"] = "99.9%"

    assert assess_table_quality(table)[
        "status"
    ] == "REVIEW_REQUIRED"