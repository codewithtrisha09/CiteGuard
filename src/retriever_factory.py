from src.diverse_retriever import DiverseRetriever


PROFILES = {
    "lite": "sparse",
    "standard": "hybrid",
    "full": "hybrid_rerank"
}


def create_retriever(profile="full", diverse=False):

    if profile not in PROFILES:
        raise ValueError(
            f"Unknown execution profile: {profile}"
        )

    if profile == "lite":

        from src.lite_retriever import LiteRetriever

        engine = LiteRetriever()

        if diverse:
            engine = DiverseRetriever(engine)

        return engine, PROFILES[profile]

    try:

        from src.retriever import HybridRetriever

    except ImportError as error:

        raise RuntimeError(
            "Full retrieval dependencies are unavailable. "
            "Install the required packages or use Lite mode."
        ) from error

    retriever = HybridRetriever(
        use_reranker=(profile == "full")
    )

    if diverse:
        retriever = DiverseRetriever(retriever)

    return retriever, PROFILES[profile]
