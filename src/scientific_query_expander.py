import re
import unicodedata


SCIENTIFIC_ALIASES = (
    ("parameters", "parameter", "params", "parameter count"),
    ("accuracy", "acc"),
    ("floating point operations", "flops"),
    ("inference latency", "inference time"),
    ("learning rate", "lr"),
    ("batch size", "batchsize"),
    ("perplexity", "ppl"),
    ("number of layers", "layer count", "depth"),
    ("precision", "positive predictive value"),
    ("recall", "sensitivity", "true positive rate"),
    ("throughput", "processing rate"),
    ("standard deviation", "std dev"),
)

STOP_WORDS = {
    "how", "many", "much", "does", "do", "did",
    "the", "a", "an", "is", "are", "was", "were",
    "have", "has", "had", "what", "which",
    "please", "tell", "me", "of", "for", "to"
}


def normalize(text):

    return " ".join(
        unicodedata.normalize(
            "NFKC", text
        ).casefold().split()
    )


def contains_phrase(text, phrase):

    return bool(re.search(
        r"(?<!\w)" + re.escape(phrase) + r"(?!\w)",
        text
    ))


def expand_scientific_query(question):

    original = normalize(question)

    if not original:
        return []

    tokens = re.findall(
        r"[\w]+(?:[-.][\w]+)*",
        original
    )

    keywords = [
        token for token in tokens
        if token not in STOP_WORDS
    ]

    aliases = []

    for group in SCIENTIFIC_ALIASES:

        if any(
            contains_phrase(original, term)
            for term in group
        ):

            for term in group:

                if not contains_phrase(original, term):
                    aliases.append(term)

    # Only expand recognized scientific terminology.
    if not aliases:
        return []

    expanded = " ".join(
        keywords + list(dict.fromkeys(aliases))
    )

    if expanded == original:
        return []

    return [expanded]


def fuse_rankings(rankings, top_k=5, rrf_k=60):

    if top_k <= 0:
        return []

    scores = {}
    records = {}

    for weight, ranking in rankings:

        seen = set()

        for rank, chunk in enumerate(ranking, 1):

            chunk_id = chunk["chunk_id"]

            if chunk_id in seen:
                continue

            seen.add(chunk_id)

            records.setdefault(
                chunk_id, dict(chunk)
            )

            scores[chunk_id] = (
                scores.get(chunk_id, 0.0)
                + weight / (rrf_k + rank)
            )

    ordered = sorted(
        scores,
        key=lambda key: (-scores[key], key)
    )

    output = []

    for rank, chunk_id in enumerate(
        ordered[:top_k], 1
    ):

        item = dict(records[chunk_id])

        item["original_rank"] = item.get("rank")
        item["rank"] = rank
        item["fusion_score"] = scores[chunk_id]
        item["score"] = scores[chunk_id]
        item["query_expansion_applied"] = True

        output.append(item)

    return output
