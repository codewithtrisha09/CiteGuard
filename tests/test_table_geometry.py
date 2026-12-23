
import pytest

from src.table_geometry import (
    group_words_into_rows,
    assign_words_to_columns,
    union_bbox,
    build_cell,
    reconstruct_geometry
)


def word(x, y, text):

    return (
        x, y,
        x + 10, y + 5,
        text
    )


def test_row_grouping():

    words = [
        word(10, 20, "Model"),
        word(50, 20.2, "Accuracy"),
        word(10, 30, "ResNet"),
        word(50, 30.1, "76.0")
    ]

    rows = group_words_into_rows(words)

    assert len(rows) == 2
    assert len(rows[0]) == 2


def test_empty_words():

    assert group_words_into_rows([]) == []


def test_column_assignment():

    columns = assign_words_to_columns(
        [
            word(10, 20, "ResNet"),
            word(60, 20, "76.0")
        ],
        [0, 40, 100]
    )

    assert columns[0][0][4] == "ResNet"
    assert columns[1][0][4] == "76.0"


def test_union_bbox():

    result = union_bbox([
        word(10, 20, "A"),
        word(30, 21, "B")
    ])

    assert result == [10, 20, 40, 26]


def test_empty_bbox():

    assert union_bbox([]) is None


def test_cell_text_order():

    cell = build_cell([
        word(30, 20, "World"),
        word(10, 20, "Hello")
    ])

    assert cell["text"] == "Hello World"
    assert cell["word_count"] == 2


def test_empty_cell():

    cell = build_cell([])

    assert cell["text"] == ""
    assert cell["bbox"] is None


def test_invalid_tolerance():

    with pytest.raises(ValueError):

        group_words_into_rows([], tolerance=0)


def test_invalid_boundaries():

    with pytest.raises(ValueError):

        assign_words_to_columns(
            [], [100, 50, 0]
        )


def test_real_efficientnet_table():

    result = reconstruct_geometry(
        pdf_path="data/pdfs/EfficientNet_2019.pdf",
        page_number=5,
        bbox=[
            335.14357424,
            105.02175616,
            506.20631072,
            213.74823216
        ],
        column_boundaries=[
            335.14, 424.0, 465.0, 506.21
        ],
        header_lines=2
    )

    assert result["row_count"] == 9

    assert result["column_count"] == 3

    assert [
        row[2] for row in result["rows"]
    ] == [
        "32", "16", "24", "40", "80",
        "112", "192", "320", "1280"
    ]

    assert all(
        cell["bbox"] is not None
        for row in result["cells"]
        for cell in row
    )
