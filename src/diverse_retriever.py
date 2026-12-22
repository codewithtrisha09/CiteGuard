
from src.document_diversity import (
    detect_documents,
    select_diverse_context
)


class DiverseRetriever:

    def __init__(self, retriever):

        self.base = retriever
        self.chunks = retriever.chunks

        self.filenames = sorted({
            c["filename"] for c in self.chunks
        })

    def retrieve(
        self,
        query,
        top_k=8,
        mode="sparse"
    ):

        if not query.strip() or top_k <= 0:
            return []

        targets = detect_documents(
            query,
            self.filenames
        )

        candidates = self.base.retrieve(
            query,
            top_k=max(top_k, 20),
            mode=mode
        )

        # For comparison questions, search separately
        # for each explicitly mentioned document.
        if len(targets) > 1:

            for filename in targets:

                focused_query = (
                    f"{filename} {query}"
                )

                focused = self.base.retrieve(
                    focused_query,
                    top_k=20,
                    mode=mode
                )

                candidates.extend([
                    chunk for chunk in focused
                    if chunk["filename"] == filename
                ])

        results = select_diverse_context(
            candidates,
            target_documents=(
                targets if len(targets) > 1 else None
            ),
            top_k=top_k
        )

        output = []

        for rank, chunk in enumerate(results, 1):

            item = dict(chunk)

            item["original_rank"] = chunk.get("rank")
            item["rank"] = rank
            item["target_documents"] = targets

            item["diversity_applied"] = (
                len(targets) > 1
            )

            output.append(item)

        return output
