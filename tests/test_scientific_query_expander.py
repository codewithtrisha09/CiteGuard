import pytest

from src.scientific_query_expander import (
    expand_scientific_query,
    fuse_rankings
)


@pytest.mark.parametrize("question,alias", [
    ("How many parameters does the model have?", "params"),
    ("What is the accuracy?", "acc"),
    ("What learning rate was used?", "lr"),
    ("What is the perplexity?", "ppl"),
    ("What is the inference latency?", "inference time"),
    ("What is the number of layers?", "depth"),
    ("What is the batch size?", "batchsize"),
    ("What is the standard deviation?", "std dev"),
])
def test_scientific_aliases(question, alias):

    expanded = expand_scientific_query(question)

    assert expanded
    assert alias in expanded[0].split() or alias in expanded[0]


def test_entity_preservation():

    expanded = expand_scientific_query(
        "How many parameters does Transformer Big have?"
    )[0]

    assert "transformer" in expanded
    assert "big" in expanded
    assert "params" in expanded


def test_no_expansion_for_general_question():

    assert expand_scientific_query(
        "Explain residual connections."
    ) == []


@pytest.mark.parametrize("question", ["", " ", "\n"])
def test_empty_query(question):

    assert expand_scientific_query(question) == []


def test_metric_distinction():

    expanded = expand_scientific_query(
        "What are the FLOPS?"
    )[0]

    assert "macs" not in expanded


def test_rank_fusion():

    a = {"chunk_id": "a", "rank": 1}
    b = {"chunk_id": "b", "rank": 2}
    c = {"chunk_id": "c", "rank": 3}

    results = fuse_rankings([
        (1.0, [a, b, c]),
        (1.0, [b, c, a])
    ])

    assert results[0]["chunk_id"] == "b"
    assert len(results) == 3


def test_duplicate_chunks():

    a = {"chunk_id": "a", "rank": 1}

    results = fuse_rankings([
        (1.0, [a, a]),
        (1.0, [a])
    ])

    assert len(results) == 1


def test_empty_rankings():

    assert fuse_rankings([]) == []


def test_top_k():

    results = fuse_rankings([
        (1.0, [
            {"chunk_id": "a"},
            {"chunk_id": "b"}
        ])
    ], top_k=1)

    assert len(results) == 1


def test_original_evidence_preserved():

    original = {
        "chunk_id": "a",
        "filename": "research.pdf",
        "page_number": 9,
        "text": "Original scientific evidence."
    }

    result = fuse_rankings([
        (1.0, [original])
    ])[0]

    for key, value in original.items():
        assert result[key] == value

    assert "fusion_score" not in original
