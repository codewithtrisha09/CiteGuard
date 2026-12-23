from src.lite_retriever import LiteRetriever

from src.scientific_query_expander import (
    expand_scientific_query,
    fuse_rankings
)


class ExpandedLiteRetriever(LiteRetriever):

    def retrieve(
        self,
        query,
        top_k=5,
        mode="sparse"
    ):

        if not query.strip() or top_k <= 0:
            return []

        expanded_queries = expand_scientific_query(
            query
        )

        if not expanded_queries:

            return super().retrieve(
                query,
                top_k=top_k,
                mode=mode
            )

        candidate_limit = max(20, top_k * 3)

        original = super().retrieve(
            query,
            top_k=candidate_limit,
            mode=mode
        )

        rankings = [(1.0, original)]

        for expanded_query in expanded_queries:

            expanded = super().retrieve(
                expanded_query,
                top_k=candidate_limit,
                mode=mode
            )

            rankings.append(
                (1.0, expanded)
            )

        results = fuse_rankings(
            rankings,
            top_k=top_k
        )

        for item in results:

            item["expanded_queries"] = (
                expanded_queries
            )

        return results
