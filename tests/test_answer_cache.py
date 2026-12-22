
import pytest

from src.answer_cache import (
    AnswerCache,
    build_cache_key,
    corpus_fingerprint
)


@pytest.fixture
def cache(tmp_path):

    return AnswerCache(
        tmp_path / "test.db"
    )


@pytest.fixture
def supported_answer():

    return {
        "status": "SUPPORTED",
        "answer": "EfficientNet-B0 has 5.3M parameters.",
        "citations": [
            {
                "filename": "EfficientNet_2019.pdf",
                "page_number": 6
            }
        ],
        "validation_errors": []
    }


def test_cache_miss(cache):

    assert cache.get("missing") is None


def test_store_supported(cache, supported_answer):

    assert cache.put("key1", supported_answer)

    assert cache.get("key1") == supported_answer


def test_cache_hit_counter(cache, supported_answer):

    cache.put("key1", supported_answer)

    cache.get("key1")
    cache.get("key1")

    assert cache.stats()["cache_hits"] == 2


@pytest.mark.parametrize(
    "status",
    ["ERROR", "ABSTAINED", "PARTIAL", "AMBIGUOUS", "CONFLICT"]
)
def test_reject_non_supported(cache, status):

    assert not cache.put(
        "key",
        {"status": status}
    )

    assert cache.get("key") is None


def test_reject_missing_citations(cache):

    assert not cache.put(
        "key",
        {
            "status": "SUPPORTED",
            "citations": []
        }
    )


def test_reject_validation_errors(cache, supported_answer):

    supported_answer["validation_errors"] = [
        "Invalid quotation"
    ]

    assert not cache.put(
        "key",
        supported_answer
    )


def test_corpus_invalidation():

    first = build_cache_key(
        "question", "corpus1", "model1"
    )

    second = build_cache_key(
        "question", "corpus2", "model1"
    )

    assert first != second


def test_model_invalidation():

    first = build_cache_key(
        "question", "corpus1", "model1"
    )

    second = build_cache_key(
        "question", "corpus1", "model2"
    )

    assert first != second


def test_configuration_invalidation():

    first = build_cache_key(
        "question", "corpus1", "model1",
        configuration={"top_k": 6}
    )

    second = build_cache_key(
        "question", "corpus1", "model1",
        configuration={"top_k": 12}
    )

    assert first != second


def test_corpus_fingerprint(tmp_path):

    path = tmp_path / "chunks.json"

    path.write_text("[]")

    first = corpus_fingerprint(path)

    path.write_text('[{"text": "New evidence"}]')

    second = corpus_fingerprint(path)

    assert first != second


def test_expired_cache(tmp_path, supported_answer):

    cache = AnswerCache(
        tmp_path / "expired.db",
        ttl_seconds=0
    )

    cache.put("key", supported_answer)

    assert cache.get("key") is None


def test_clear_cache(cache, supported_answer):

    cache.put("key", supported_answer)

    cache.clear()

    assert cache.get("key") is None


def test_cache_persistence(tmp_path, supported_answer):

    path = tmp_path / "persistent.db"

    first = AnswerCache(path)

    first.put("key", supported_answer)

    second = AnswerCache(path)

    assert second.get("key") == supported_answer
