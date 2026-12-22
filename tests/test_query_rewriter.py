
from src.query_rewriter import (
    rewrite_question,
    extract_models
)


def history(question):
    return [{
        "question": question,
        "resolved_question": question
    }]


def test_extract_models():
    assert extract_models(
        "Compare ResNet and DenseNet"
    ) == ["ResNet", "DenseNet"]


def test_no_history():
    result = rewrite_question(
        "What about B7?",
        []
    )
    assert not result["rewritten"]


def test_independent_question():
    result = rewrite_question(
        "What is VGG?",
        history("Explain ResNet.")
    )
    assert not result["rewritten"]


def test_efficientnet_variant():
    result = rewrite_question(
        "What about B7?",
        history(
            "How many parameters does EfficientNet-B0 have?"
        )
    )
    assert result["resolved_question"] == (
        "How many parameters does EfficientNet-B7 have?"
    )
    assert result["rewritten"]


def test_short_variant():
    result = rewrite_question(
        "B3?",
        history(
            "What is the accuracy of EfficientNet-B0?"
        )
    )
    assert result["resolved_question"] == (
        "What is the accuracy of EfficientNet-B3?"
    )


def test_model_substitution():
    result = rewrite_question(
        "What about DenseNet?",
        history("How does ResNet work?")
    )
    assert result["resolved_question"] == (
        "How does DenseNet work?"
    )


def test_pronoun_resolution():
    result = rewrite_question(
        "How does it work?",
        history("What is MobileNetV2?")
    )
    assert result["resolved_question"] == (
        "How does MobileNetV2 work?"
    )


def test_possessive_reference():
    result = rewrite_question(
        "What is its accuracy?",
        history("Explain EfficientNet-B7.")
    )
    assert result["resolved_question"] == (
        "What is EfficientNet-B7's accuracy?"
    )


def test_ambiguous_reference():
    result = rewrite_question(
        "How many parameters does it have?",
        history("Compare ResNet and DenseNet.")
    )
    assert result["requires_clarification"]


def test_empty_question():
    result = rewrite_question("", [])
    assert not result["rewritten"]


def test_unknown_architecture():
    result = rewrite_question(
        "What about B7?",
        history("Explain ResNet.")
    )
    assert not result["rewritten"]


def test_standalone_question_with_pronoun():
    result = rewrite_question(
        "How does ResNet improve its accuracy?",
        []
    )
    assert not result["requires_clarification"]
    assert not result["rewritten"]


def test_explicit_model_not_overwritten():
    result = rewrite_question(
        "How does VGG improve its accuracy?",
        history("Explain ResNet.")
    )
    assert not result["rewritten"]
    assert result["resolved_question"] == (
        "How does VGG improve its accuracy?"
    )


def test_follow_up_after_conversation_reset():
    result = rewrite_question(
        "What about B7?",
        []
    )
    assert result["requires_clarification"]
    assert result["method"] == "MISSING_CONTEXT"
    assert not result["rewritten"]
