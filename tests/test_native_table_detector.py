
import pytest

from src.native_table_detector import (
    bbox_area,
    intersection_area,
    find_expanded_region,
    detect_native_tables
)


def test_bbox_area():

    assert bbox_area([0, 0, 10, 20]) == 200


def test_intersection():

    assert intersection_area(
        [0, 0, 10, 10],
        [5, 5, 15, 15]
    ) == 25


def test_no_intersection():

    assert intersection_area(
        [0, 0, 10, 10],
        [20, 20, 30, 30]
    ) == 0


def test_expanded_region():

    candidate = {
        "bbox": [0, 0, 30, 30]
    }

    result = find_expanded_region(
        [5, 5, 20, 20],
        [candidate]
    )

    assert result == candidate


def test_smallest_matching_region():

    candidates = [
        {"bbox": [0, 0, 100, 100]},
        {"bbox": [0, 0, 30, 30]}
    ]

    result = find_expanded_region(
        [5, 5, 20, 20],
        candidates
    )

    assert result == candidates[1]


def test_unrelated_region():

    result = find_expanded_region(
        [0, 0, 10, 10],
        [{"bbox": [20, 20, 30, 30]}]
    )

    assert result is None


def test_invalid_region():

    with pytest.raises(ValueError):

        find_expanded_region(
            [0, 0, 0, 0],
            []
        )


def test_real_efficientnet_detection():

    candidates = detect_native_tables(
        "data/pdfs/EfficientNet_2019.pdf",
        6
    )

    assert candidates

    expanded = find_expanded_region(
        [
            206.842770175,
            126.83525672,
            421.06024489,
            413.51752456
        ],
        candidates
    )

    assert expanded is not None

    assert "Model" in expanded["rows"][0][0]

    assert expanded["bbox"][0] < 206

    assert expanded["bbox"][2] > 421


def test_real_densenet_detection():

    candidates = detect_native_tables(
        "data/pdfs/DenseNet_2016.pdf",
        4
    )

    assert any(
        table["column_count"] == 6
        and "DenseNet-264" in table["rows"][0]
        for table in candidates
    )


def test_invalid_page():

    with pytest.raises(ValueError):

        detect_native_tables(
            "data/pdfs/EfficientNet_2019.pdf",
            0
        )
