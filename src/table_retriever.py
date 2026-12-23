import re
import unicodedata

from src.table_evidence_store import TableEvidenceStore


METRIC_PATTERNS = {
    "Top-1 Acc.": (
        r"\btop[\s-]*1\b"
    ),
    "Top-5 Acc.": (
        r"\btop[\s-]*5\b"
    ),
    "Parameters": (
        r"\b(?:parameters?|params?|parameter count)\b"
    ),
    "FLOPS": (
        r"\b(?:flops?|floating.point operations)\b"
    )
}


def normalize_query(text):

    return unicodedata.normalize(
        "NFKC", str(text)
    ).casefold().strip()


class TableRetriever:

    def __init__(
        self,
        evidence_path="storage/table_evidence.json",
        pdf_directory="data/pdfs"
    ):

        self.store = TableEvidenceStore(
            evidence_path
        )

        self.pdf_directory = pdf_directory

    def retrieve(self, question):

        query = normalize_query(question)

        integrity = self.store.validate_sources(
            self.pdf_directory
        )

        valid_records = integrity["valid_records"]

        available_models = sorted({
            record["model"]
            for record in valid_records
        })

        models = [
            model
            for model in available_models
            if re.search(
                r"(?<![\w-])"
                + re.escape(normalize_query(model))
                + r"(?![\w-])",
                query
            )
        ]

        metrics = [
            metric
            for metric, pattern in METRIC_PATTERNS.items()
            if re.search(
                pattern,
                query,
                re.IGNORECASE
            )
        ]

        # Generic accuracy is ambiguous because
        # top-1 and top-5 are different metrics.
        if not metrics and re.search(
            r"\baccuracy\b", query
        ):

            metrics = [
                "Top-1 Acc.",
                "Top-5 Acc."
            ]

        result = {
            "question": question,
            "models": models,
            "metrics": metrics,
            "evidence": [],
            "stale_records_excluded": (
                integrity["stale_count"]
            ),
            "status": "NO_MATCH",
            "eligible_for_numerical_reasoning": False
        }

        if not models or not metrics:
            return result

        evidence = [
            record
            for record in valid_records
            if record["model"] in models
            and record["metric"] in metrics
        ]

        result["evidence"] = evidence

        if evidence:

            result["status"] = "MATCHED"

            result["eligible_for_numerical_reasoning"] = (
                len(evidence) == len(models) * len(metrics)
                and all(
                    record.get(
                        "independently_verified", False
                    )
                    for record in evidence
                )
            )

        return result