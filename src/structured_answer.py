import re
import unicodedata


def try_structured_answer(question, retriever):

    query = unicodedata.normalize(
        "NFKC", question).casefold().strip().rstrip("?.!").strip()
    

    # Strict allowlist of supported question formats.
    model_pattern = r"efficientnet-b[0-7]"

    patterns = [
        rf"how many parameters does ({model_pattern}) have",
        rf"what (?:is|are) the (?:number of )?parameters of ({model_pattern})",
        rf"what is the (?:top-1 |top-5 )?accuracy of ({model_pattern})(?: on imagenet)?",
        rf"what (?:is|are) the flops of ({model_pattern})",
        rf"compare the parameters of ({model_pattern}) and ({model_pattern})",
        rf"({model_pattern}) (?:parameters|flops|top-1 accuracy|top-5 accuracy)"
    ]

    if not any(
        re.fullmatch(pattern, query)
        for pattern in patterns
    ):
        return None

    result = retriever.retrieve(question)

    if result["status"] != "MATCHED":
        return None

    if not result["eligible_for_numerical_reasoning"]:
        return None

    records = result["evidence"]

    if not records:
        return None

    expected = {
        (model, metric)
        for model in result["models"]
        for metric in result["metrics"]
    }

    actual = {
        (record["model"], record["metric"])
        for record in records
    }

    if actual != expected or len(records) != len(expected):
        return None

    lines = []
    citations = []

    for record in records:

        source = record["source"]

        if record.get("dataset") != "ImageNet":
            return None

        if not record.get("independently_verified"):
            return None

        if not record.get("reference_matched"):
            return None

        if not source.get("identity_bbox"):
            return None

        if not source.get("cell_bbox"):
            return None

        if source.get("printed_table_number") != 2:
            return None

        if source["filename"] != "EfficientNet_2019.pdf":
            return None

        if source["page_number"] != 6:
            return None

        model = record["model"]
        metric = record["metric"]
        value = record["raw_value"]

        filename = source["filename"]
        page = source["page_number"]

        lines.append(
            f"{model} — {metric}: {value}. "
            f"[{filename}, p. {page}]"
        )

        citations.append({
            "chunk_id": record["evidence_id"],
            "filename": filename,
            "page_number": page,
            "section_title": (
                "Table 2: EfficientNet Performance "
                "Results on ImageNet"
            ),
            "quote": value,
            "model": model,
            "metric": metric,
            "dataset": "ImageNet",
            "structured_evidence": True,
            "document_sha256": source["document_sha256"],
            "bounding_boxes": [
                source["identity_bbox"],
                source["cell_bbox"]
            ]
        })

    return {
        "question": question,
        "status": "SUPPORTED",
        "answer": (
            "Reported results from ImageNet Table 2:\n\n"
            + "\n\n".join(lines)
        ),
        "citations": citations,
        "claims": [],
        "answer_method": "VERIFIED_TABLE_LOOKUP",
        "table_retrieval": {
            "status": "VERIFIED_LOOKUP",
            "matched_records": len(records),
            "promoted_chunks": 0
        },
        "usage": {
            "api_calls": 0,
            "input_tokens": 0,
            "output_tokens": 0
        }
    }