 
import json
 
import faiss
import pytest
 
from config import (
    FAISS_PATH,
    METADATA_PATH,
    MANIFEST_PATH,
    CHUNKS_PATH
)
 
from src.embeddings import file_hash
 
from src.retriever import (
    HybridRetriever,
    tokenize,
    reciprocal_rank_fusion
)
 
 
@pytest.fixture(scope="module")
def retriever():
    return HybridRetriever(use_reranker=True)
 
 
def test_index_files_exist():
    assert FAISS_PATH.exists()
    assert METADATA_PATH.exists()
    assert MANIFEST_PATH.exists()
 
 
def test_index_metadata_alignment():
    index = faiss.read_index(str(FAISS_PATH))
 
    with METADATA_PATH.open(encoding="utf-8") as f:
        chunks = json.load(f)
 
    assert index.ntotal == len(chunks)
 
 
def test_manifest_integrity():
 
    with MANIFEST_PATH.open(encoding="utf-8") as f:
        manifest = json.load(f)
 
    assert manifest["chunks_sha256"] == file_hash(CHUNKS_PATH)
    assert manifest["index_sha256"] == file_hash(FAISS_PATH)
    assert manifest["metadata_sha256"] == file_hash(METADATA_PATH)
 
 
def test_tokenization():
 
    tokens = tokenize(
        "ResNet-50 achieves 76.0% accuracy"
    )
 
    assert "resnet-50" in tokens
    assert "76.0%" in tokens
 
 
def test_reciprocal_rank_fusion():
 
    ranked = reciprocal_rank_fusion([
        [1, 2, 3],
        [2, 1, 4]
    ])
 
    assert ranked[0][0] in {1, 2}
    assert len(ranked) == 4
 
 
def test_dense_retrieval(retriever):
 
    results = retriever.retrieve(
        "Residual learning",
        mode="dense"
    )
 
    assert len(results) > 0
 
 
def test_sparse_retrieval(retriever):
 
    results = retriever.retrieve(
        "MobileNetV2",
        mode="sparse"
    )
 
    assert len(results) > 0
 
 
def test_hybrid_retrieval(retriever):
 
    results = retriever.retrieve(
        "EfficientNet model scaling",
        mode="hybrid"
    )
 
    assert len(results) > 0
 
 
def test_reranked_retrieval(retriever):
 
    results = retriever.retrieve(
        "What are residual connections?",
        mode="hybrid_rerank"
    )
 
    assert len(results) > 0
 
    assert all(
        r["reranker_score"] is not None
        for r in results
    )
 
 
def test_retrieval_metadata(retriever):
 
    results = retriever.retrieve(
        "ImageNet classification",
        mode="hybrid"
    )
 
    required = {
        "chunk_id",
        "filename",
        "page_number",
        "section_title",
        "text",
        "score"
    }
 
    for result in results:
        assert required.issubset(result)
 
 
def test_no_duplicate_results(retriever):
 
    results = retriever.retrieve(
        "Convolutional neural networks"
    )
 
    ids = [r["chunk_id"] for r in results]
 
    assert len(ids) == len(set(ids))
 
 
def test_top_k(retriever):
 
    results = retriever.retrieve(
        "ImageNet accuracy",
        top_k=3
    )
 
    assert len(results) == 3
 
 
def test_empty_query(retriever):
 
    assert retriever.retrieve("") == []
    assert retriever.retrieve("   ") == []
 
 
def test_unknown_keyword(retriever):
 
    results = retriever.retrieve(
        "zzzxxyyqqq123456789",
        mode="sparse"
    )
 
    assert results == []
 
 
def test_invalid_mode(retriever):
 
    with pytest.raises(ValueError):
        retriever.retrieve(
            "ResNet", mode="invalid"
        )
 
 
def test_zero_top_k(retriever):
 
    assert retriever.retrieve(
        "ResNet", top_k=0
    ) == []
