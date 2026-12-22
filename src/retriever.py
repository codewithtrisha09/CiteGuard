 
import json
import re
from collections import defaultdict
 
import faiss
import numpy as np
 
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder
 
from config import (
    FAISS_PATH,
    METADATA_PATH,
    MANIFEST_PATH,
    CHUNKS_PATH,
    EMBEDDING_MODEL,
    RERANKER_MODEL,
    DEVICE,
    DENSE_TOP_K,
    SPARSE_TOP_K,
    FUSION_TOP_K,
    FINAL_TOP_K,
    RRF_K
)
 
from src.embeddings import (
    EmbeddingEngine,
    embedding_text,
    file_hash
)
 
 
def tokenize(text):
    tokens = re.findall(
        r"[a-z0-9]+(?:[.\-][a-z0-9]+)*%?",
        text.lower()
    )
 
    expanded = []
 
    for token in tokens:
        expanded.append(token)
 
        if "-" in token:
            expanded.extend(token.split("-"))
 
    return expanded
 
 
def reciprocal_rank_fusion(rankings, k=RRF_K):
    scores = defaultdict(float)
 
    for ranking in rankings:
        for rank, index in enumerate(ranking, 1):
            scores[index] += 1 / (k + rank)
 
    return sorted(
        scores.items(),
        key=lambda item: (-item[1], item[0])
    )
 
 
class HybridRetriever:
 
    def __init__(self, use_reranker=True):
 
        for path in [
            FAISS_PATH,
            METADATA_PATH,
            MANIFEST_PATH,
            CHUNKS_PATH
        ]:
            if not path.exists():
                raise FileNotFoundError(
                    f"Missing {path}. Run build_index.py."
                )
 
        with MANIFEST_PATH.open(encoding="utf-8") as f:
            manifest = json.load(f)
 
        if manifest["chunks_sha256"] != file_hash(CHUNKS_PATH):
            raise RuntimeError("Chunks changed. Rebuild index.")
 
        if manifest["embedding_model"] != EMBEDDING_MODEL:
            raise RuntimeError("Embedding model changed.")
 
        if (
            manifest["index_sha256"] != file_hash(FAISS_PATH)
            or manifest["metadata_sha256"] != file_hash(METADATA_PATH)
        ):
            raise RuntimeError("Index integrity check failed.")
 
        with METADATA_PATH.open(encoding="utf-8") as f:
            self.chunks = json.load(f)
 
        self.index = faiss.read_index(str(FAISS_PATH))
 
        if self.index.ntotal != len(self.chunks):
            raise RuntimeError("Index metadata mismatch.")
 
        self.embedder = EmbeddingEngine()
 
        self.corpus = [
            embedding_text(chunk)
            for chunk in self.chunks
        ]
 
        self.tokenized_corpus = [
            tokenize(text) for text in self.corpus
        ]
 
        self.bm25 = BM25Okapi(self.tokenized_corpus)
 
        self.vocabulary = {
            token
            for document in self.tokenized_corpus
            for token in document
        }
 
        self.reranker = None
 
        if use_reranker:
            self.reranker = CrossEncoder(
                RERANKER_MODEL,
                device=DEVICE,
                max_length=512
            )
 
    def dense_search(self, query, top_k=DENSE_TOP_K):
 
        if not query.strip() or top_k <= 0:
            return []
 
        vector = self.embedder.encode([query])
 
        top_k = min(top_k, self.index.ntotal)
 
        scores, indices = self.index.search(
            vector, top_k
        )
 
        return [
            (int(index), float(score))
            for index, score in zip(indices[0], scores[0])
            if index >= 0
        ]
 
    def sparse_search(self, query, top_k=SPARSE_TOP_K):
 
        tokens = tokenize(query)
 
        if not tokens or top_k <= 0:
            return []
 
        if not any(t in self.vocabulary for t in tokens):
            return []
 
        scores = self.bm25.get_scores(tokens)
 
        indices = np.argsort(-scores, kind="stable")
 
        return [
            (int(index), float(scores[index]))
            for index in indices
            if scores[index] > 0
        ][:top_k]
 
    def rerank(self, query, candidates):
 
        if not candidates:
            return []
 
        if self.reranker is None:
            return candidates
 
        pairs = [
            (query, self.corpus[index])
            for index, _ in candidates
        ]
 
        scores = self.reranker.predict(
            pairs,
            show_progress_bar=False
        )
 
        ranked = [
            (index, float(score))
            for (index, _), score in zip(candidates, scores)
        ]
 
        return sorted(ranked, key=lambda item: -item[1])
 
    def retrieve(
        self,
        query,
        top_k=FINAL_TOP_K,
        mode="hybrid_rerank"
    ):
 
        valid_modes = {
            "dense",
            "sparse",
            "hybrid",
            "hybrid_rerank"
        }
 
        if mode not in valid_modes:
            raise ValueError(f"Unknown mode: {mode}")
 
        if not query.strip() or top_k <= 0:
            return []
 
        dense = []
        sparse = []
 
        if mode != "sparse":
            dense = self.dense_search(
                query, max(DENSE_TOP_K, top_k)
            )
 
        if mode != "dense":
            sparse = self.sparse_search(
                query, max(SPARSE_TOP_K, top_k)
            )
 
        dense_scores = dict(dense)
        sparse_scores = dict(sparse)
        fusion_scores = {}
 
        if mode == "dense":
            ranked = dense
 
        elif mode == "sparse":
            ranked = sparse
 
        else:
            fused = reciprocal_rank_fusion([
                [index for index, _ in dense],
                [index for index, _ in sparse]
            ])
 
            fusion_scores = dict(fused)
 
            candidates = fused[
                :max(FUSION_TOP_K, top_k)
            ]
 
            if mode == "hybrid_rerank":
 
                if self.reranker is None:
                    raise RuntimeError(
                        "Reranker not initialized."
                    )
 
                ranked = self.rerank(query, candidates)
 
            else:
                ranked = candidates
 
        results = []
 
        for rank, (index, score) in enumerate(
            ranked[:top_k], 1
        ):
            result = dict(self.chunks[index])
 
            result.update({
                "rank": rank,
                "retrieval_mode": mode,
                "score": round(score, 6),
                "dense_score": dense_scores.get(index),
                "sparse_score": sparse_scores.get(index),
                "fusion_score": fusion_scores.get(index),
                "reranker_score": (
                    score if mode == "hybrid_rerank" else None
                )
            })
 
            results.append(result)
 
        return results
