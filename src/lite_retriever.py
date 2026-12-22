
import json
import re
import math
import unicodedata

from collections import Counter
from pathlib import Path


def tokenize(text):

    text = unicodedata.normalize("NFKC", text)
    text = text.lower()

    tokens = re.findall(
        r"[a-z0-9]+(?:[.\-][a-z0-9]+)*%?",
        text
    )

    expanded = []

    for token in tokens:
        expanded.append(token)

        if "-" in token:
            expanded.extend(token.split("-"))

    return expanded


class LiteRetriever:

    def __init__(
        self,
        chunks_path="data/processed/chunks.json",
        k1=1.5,
        b=0.75
    ):

        self.chunks_path = Path(chunks_path)

        if not self.chunks_path.exists():
            raise FileNotFoundError(
                "Chunks not found. Run ingestion first."
            )

        self.chunks = json.loads(
            self.chunks_path.read_text(encoding="utf-8")
        )

        if not self.chunks:
            raise ValueError("Document collection is empty.")

        self.k1 = k1
        self.b = b

        self.corpus = [
            tokenize(
                f"{c['filename']} "
                f"{c['section_title']} "
                f"{c['text']}"
            )
            for c in self.chunks
        ]

        self.doc_lengths = [
            len(tokens) for tokens in self.corpus
        ]

        self.avgdl = (
            sum(self.doc_lengths) / len(self.corpus)
        ) or 1

        self.term_frequencies = [
            Counter(tokens) for tokens in self.corpus
        ]

        self.document_frequencies = Counter()

        for tokens in self.corpus:
            self.document_frequencies.update(set(tokens))

        self.total_documents = len(self.corpus)

        self.idf = {
            term: math.log(
                1 + (
                    self.total_documents - frequency + 0.5
                ) / (frequency + 0.5)
            )
            for term, frequency
            in self.document_frequencies.items()
        }

    def score_document(self, query_tokens, index):

        score = 0.0

        frequencies = self.term_frequencies[index]
        length = self.doc_lengths[index]

        for term in query_tokens:

            frequency = frequencies.get(term, 0)

            if not frequency:
                continue

            denominator = frequency + self.k1 * (
                1 - self.b
                + self.b * length / self.avgdl
            )

            score += self.idf.get(term, 0) * (
                frequency * (self.k1 + 1)
            ) / denominator

        return score

    def retrieve(
        self,
        query,
        top_k=5,
        mode="sparse"
    ):

        if mode not in {"sparse", "lite"}:
            raise ValueError(
                f"Lite mode does not support {mode}"
            )

        if not query.strip() or top_k <= 0:
            return []

        tokens = tokenize(query)

        if not tokens:
            return []

        ranked = []

        for index in range(self.total_documents):

            score = self.score_document(tokens, index)

            if score > 0:
                ranked.append((index, score))

        ranked.sort(
            key=lambda item: (-item[1], item[0])
        )

        results = []

        for rank, (index, score) in enumerate(
            ranked[:top_k], 1
        ):

            result = dict(self.chunks[index])

            result.update({
                "rank": rank,
                "retrieval_mode": "lite",
                "score": round(score, 6),
                "dense_score": None,
                "sparse_score": score,
                "fusion_score": None,
                "reranker_score": None
            })

            results.append(result)

        return results
