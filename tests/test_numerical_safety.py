from copy import deepcopy
from decimal import Decimal

import pytest

from src.numerical_reasoner import NumericalReasoner


@pytest.fixture
def reasoner():
    return NumericalReasoner()


def test_incompatible_units(reasoner):
    first = reasoner.get_record("EfficientNet-B7", "Parameters")
    second = deepcopy(first)
    second["unit"] = "flops"

    with pytest.raises(ValueError):
        reasoner.check_compatibility(first, second)


def test_incompatible_datasets(reasoner):
    first = reasoner.get_record("EfficientNet-B7", "Top-1 Acc.")
    second = deepcopy(first)
    second["dataset"] = "Private dataset"

    with pytest.raises(ValueError):
        reasoner.check_compatibility(first, second)


def test_incompatible_source(reasoner):
    first = reasoner.get_record("EfficientNet-B7", "Parameters")
    second = deepcopy(first)
    second["source"]["document_sha256"] = "different_hash"

    with pytest.raises(ValueError):
        reasoner.check_compatibility(first, second)


@pytest.mark.parametrize("value", ["NaN", "Infinity", "-1"])
def test_invalid_values(reasoner, value):
    with pytest.raises(ValueError):
        reasoner.value({"normalized_value": value})


@pytest.mark.parametrize("operation", ["ratio", "relative_change"])
def test_zero_baseline(reasoner, monkeypatch, operation):
    records = deepcopy(reasoner.verified_records())

    for record in records:
        if (
            record["model"] == "EfficientNet-B0"
            and record["metric"] == "Parameters"
        ):
            record["normalized_value"] = "0"

    monkeypatch.setattr(
        reasoner, "verified_records", lambda: records
    )

    with pytest.raises(ValueError):
        reasoner.calculate(
            "EfficientNet-B7",
            "EfficientNet-B0",
            "Parameters",
            operation
        )


def test_missing_evidence(reasoner, monkeypatch):
    monkeypatch.setattr(
        reasoner, "verified_records", lambda: []
    )

    with pytest.raises(ValueError):
        reasoner.calculate(
            "EfficientNet-B7",
            "EfficientNet-B0",
            "Parameters",
            "difference"
        )


def test_duplicate_evidence(reasoner):
    record = reasoner.get_record(
        "EfficientNet-B0", "Parameters"
    )

    with pytest.raises(ValueError):
        reasoner.get_record(
            "EfficientNet-B0",
            "Parameters",
            [record, deepcopy(record)]
        )


def test_incomplete_ranking(reasoner, monkeypatch):
    records = [
        r for r in reasoner.verified_records()
        if r["model"] != "EfficientNet-B7"
    ]

    monkeypatch.setattr(
        reasoner, "verified_records", lambda: records
    )

    with pytest.raises(ValueError):
        reasoner.rank("Top-1 Acc.")


def test_stale_source(reasoner, tmp_path):
    reasoner.pdf_directory = tmp_path

    assert reasoner.verified_records() == []


def test_unverified_evidence(reasoner, monkeypatch):
    records = deepcopy(reasoner.store.records)

    for record in records:
        record["independently_verified"] = False

    monkeypatch.setattr(
        reasoner.store,
        "validate_sources",
        lambda *args: {
            "valid_records": records,
            "stale_records": [],
            "valid_count": len(records),
            "stale_count": 0
        }
    )

    assert reasoner.verified_records() == []


def test_invalid_ranking_direction(reasoner):
    with pytest.raises(ValueError):
        reasoner.rank("Parameters", direction="random")


def test_negative_constraint(reasoner):
    with pytest.raises(ValueError):
        reasoner.rank(
            "Top-1 Acc.",
            constraint_metric="Parameters",
            constraint_value=-1
        )


def test_same_model_difference(reasoner):
    result = reasoner.calculate(
        "EfficientNet-B0",
        "EfficientNet-B0",
        "Parameters",
        "difference"
    )

    assert Decimal(result["result"]) == 0
