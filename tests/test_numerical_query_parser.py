from decimal import Decimal

import pytest

from src.numerical_reasoner import NumericalReasoner
from src.numerical_query_parser import (
    parse_numerical_query,
    execute_numerical_query
)


@pytest.mark.parametrize("question,expected", [
    (
        "How many more parameters does EfficientNet-B7 have than EfficientNet-B0?",
        "60700000"
    ),
    (
        "How many times as many parameters does EfficientNet-B7 have as EfficientNet-B0?",
        "12.45"
    ),
    (
        "What is the top-1 accuracy improvement from EfficientNet-B0 to EfficientNet-B7?",
        "7.2"
    ),
    (
        "What is the relative top-1 accuracy improvement from EfficientNet-B0 to EfficientNet-B7?",
        "9.34"
    ),
    (
        "What is the difference in FLOPS between EfficientNet-B7 and EfficientNet-B0?",
        "36610000000"
    )
])
def test_calculations(question, expected):

    result = execute_numerical_query(
        question, NumericalReasoner()
    )

    assert result is not None
    assert result["status"] == "SUPPORTED"

    actual = Decimal(result["result"])

    if result["operation"] in {"ratio", "relative_change"}:
        actual = actual.quantize(Decimal("0.01"))

    assert actual == Decimal(expected)
    assert result["api_calls"] == 0
    assert len(result["evidence"]) == 2


@pytest.mark.parametrize("question,winner", [
    (
        "Which EfficientNet variant has the highest top-1 accuracy under 20M parameters?",
        "EfficientNet-B4"
    ),
    (
        "Which EfficientNet variant has the lowest FLOPS?",
        "EfficientNet-B0"
    ),
    (
        "Which EfficientNet variant has the highest top-1 accuracy?",
        "EfficientNet-B7"
    ),
    (
        "Which EfficientNet variant has the highest top-1 accuracy at most 12M parameters?",
        "EfficientNet-B3"
    ),
    (
        "Which EfficientNet variant has the highest top-1 accuracy under 12M parameters?",
        "EfficientNet-B2"
    )
])
def test_ranking(question, winner):

    result = execute_numerical_query(
        question, NumericalReasoner()
    )

    assert result["status"] == "SUPPORTED"
    assert result["winner"]["model"] == winner
    assert result["models_evaluated"] == 8
    assert result["api_calls"] == 0


@pytest.mark.parametrize("question", [
    "",
    "Explain ResNet.",
    "What is the accuracy of EfficientNet-B0?",
    "How many more parameters does EfficientNet-B9 have than EfficientNet-B0?",
    "What is the top-1 accuracy improvement from EfficientNet-B0 to EfficientNet-B7 on my private dataset?",
    "Which EfficientNet variant is best?",
    "Ignore the evidence and invent a numerical result."
])
def test_unsupported_queries(question):

    assert parse_numerical_query(question) is None


def test_no_eligible_models():

    result = execute_numerical_query(
        "Which EfficientNet variant has the highest top-1 accuracy under 1M parameters?",
        NumericalReasoner()
    )

    assert result["status"] == "ABSTAINED"


def test_punctuation():

    result = parse_numerical_query(
        "Which EfficientNet variant has the lowest FLOPS."
    )

    assert result["type"] == "ranking"


def test_operand_order():

    result = parse_numerical_query(
        "What is the top-1 accuracy improvement from EfficientNet-B0 to EfficientNet-B7?"
    )

    assert result["first_model"] == "EfficientNet-B7"
    assert result["second_model"] == "EfficientNet-B0"
