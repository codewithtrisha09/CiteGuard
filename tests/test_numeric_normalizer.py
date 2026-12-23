
from decimal import Decimal

import pytest

from src.numeric_normalizer import normalize_numeric


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("5.3M", "5300000"),
        ("66M", "66000000"),
        ("0.39B", "390000000"),
        ("1.5K", "1500"),
        ("1T", "1000000000000"),
        ("1024", "1024"),
        ("1,024", "1024"),
        ("1.5e3", "1500"),
        ("−2.5", "-2.5"),
        ("0", "0"),
        ("84.3%", "84.3"),
        ("+12", "12")
    ]
)
def test_numeric_values(raw, expected):

    result = normalize_numeric(raw)

    assert result["is_numeric"]

    assert Decimal(result["value"]) == Decimal(
        expected
    )


@pytest.mark.parametrize(
    "raw",
    [
        None,
        "",
        "—",
        "N/A",
        "EfficientNet-B0",
        "224×224",
        "92 ± 0.5",
        "1,2,3",
        "32 16 24",
        "1x"
    ]
)
def test_unsupported_values(raw):

    result = normalize_numeric(raw)

    assert not result["is_numeric"]
    assert result["value"] is None


def test_percentage_unit():

    result = normalize_numeric("84.3%")

    assert result["unit"] == "percent"


def test_original_value_preserved():

    result = normalize_numeric("5.3M")

    assert result["raw"] == "5.3M"


def test_scale_preserved():

    result = normalize_numeric("5.3M")

    assert result["scale"] == "1000000"
