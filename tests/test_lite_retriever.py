
import pytest

from src.lite_retriever import LiteRetriever, tokenize
from src.retriever_factory import create_retriever


@pytest.fixture(scope="module")
def retriever():
    return LiteRetriever()


def test_lite_initialization(retriever):
    assert len(retriever.chunks) > 0


def test_lite_retrieval(retriever):
    results = retriever.retrieve("EfficientNet-B0")
    assert len(results) > 0


def test_top_k(retriever):
    assert len(
        retriever.retrieve("ImageNet", top_k=3)
    ) == 3


def test_empty_query(retriever):
    assert retriever.retrieve("") == []


def test_unknown_term(retriever):
    assert retriever.retrieve("zzxxqq987654") == []


def test_metadata(retriever):
    result = retriever.retrieve("ResNet")[0]

    required = {
        "filename",
        "page_number",
        "section_title",
        "chunk_id",
        "text"
    }

    assert required.issubset(result)


def test_unicode_normalization():
    assert tokenize("efﬁcient") == tokenize("efficient")


def test_invalid_mode(retriever):
    with pytest.raises(ValueError):
        retriever.retrieve("ResNet", mode="dense")


def test_factory():
    engine, mode = create_retriever("lite")

    assert isinstance(engine, LiteRetriever)
    assert mode == "sparse"


def test_invalid_profile():
    with pytest.raises(ValueError):
        create_retriever("invalid")
