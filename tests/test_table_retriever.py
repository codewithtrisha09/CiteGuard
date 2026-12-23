import hashlib

import pytest

from src.table_evidence_store import TableEvidenceStore
from src.table_retriever import TableRetriever


@pytest.fixture
def retriever(tmp_path):

    pdf_directory = tmp_path / "pdfs"
    pdf_directory.mkdir()

    pdf_path = pdf_directory / "EfficientNet_2019.pdf"
    pdf_path.write_bytes(b"synthetic source for testing")

    fingerprint = hashlib.sha256(
        pdf_path.read_bytes()
    ).hexdigest()

    records = []

    values = {
        "EfficientNet-B0": {
            "Parameters": ("5.3M", "5300000"),
            "Top-1 Acc.": ("77.1%", "77.1"),
            "Top-5 Acc.": ("93.3%", "93.3"),
            "FLOPS": ("0.39B", "390000000")
        },
        "EfficientNet-B7": {
            "Parameters": ("66M", "66000000"),
            "Top-1 Acc.": ("84.3%", "84.3"),
            "Top-5 Acc.": ("97.0%", "97.0"),
            "FLOPS": ("37B", "37000000000")
        }
    }

    for model, metrics in values.items():

        for metric, (raw, normalized) in metrics.items():

            records.append({
                "evidence_id": f"{model}_{metric}",
                "model": model,
                "metric": metric,
                "raw_value": raw,
                "normalized_value": normalized,
                "reference_matched": True,
                "independently_verified": False,
                "source": {
                    "filename": pdf_path.name,
                    "document_sha256": fingerprint,
                    "page_number": 6,
                    "cell_bbox": [10, 20, 30, 40]
                }
            })

    evidence_path = tmp_path / "evidence.json"

    store = TableEvidenceStore(evidence_path)
    store.save(records)

    return TableRetriever(
        evidence_path=evidence_path,
        pdf_directory=pdf_directory
    )


def test_parameter_retrieval(retriever):

    result = retriever.retrieve(
        "How many parameters does EfficientNet-B0 have?"
    )

    assert result["status"] == "MATCHED"
    assert len(result["evidence"]) == 1
    assert result["evidence"][0]["raw_value"] == "5.3M"


def test_top1_retrieval(retriever):

    result = retriever.retrieve(
        "What is EfficientNet-B7's top-1 accuracy?"
    )

    assert len(result["evidence"]) == 1
    assert result["evidence"][0]["raw_value"] == "84.3%"


def test_top5_retrieval(retriever):

    result = retriever.retrieve(
        "EfficientNet-B7 top-5 accuracy"
    )

    assert len(result["evidence"]) == 1
    assert result["evidence"][0]["raw_value"] == "97.0%"


def test_multiple_models(retriever):

    result = retriever.retrieve(
        "Compare EfficientNet-B0 and EfficientNet-B7 parameters"
    )

    assert len(result["models"]) == 2
    assert len(result["evidence"]) == 2


def test_generic_accuracy(retriever):

    result = retriever.retrieve(
        "What is EfficientNet-B0's accuracy?"
    )

    assert len(result["metrics"]) == 2
    assert len(result["evidence"]) == 2


def test_flops(retriever):

    result = retriever.retrieve(
        "EfficientNet-B7 FLOPS"
    )

    assert result["evidence"][0]["raw_value"] == "37B"


def test_unknown_model(retriever):

    result = retriever.retrieve(
        "ResNet-50 parameters"
    )

    assert result["status"] == "NO_MATCH"


def test_private_dataset(retriever):

    result = retriever.retrieve(
        "What is the accuracy on my private dataset?"
    )

    assert result["status"] == "NO_MATCH"


def test_case_insensitive(retriever):

    result = retriever.retrieve(
        "efficientnet-b0 PARAMETERS"
    )

    assert result["status"] == "MATCHED"


def test_unicode_ligature(retriever):

    result = retriever.retrieve(
        "EfﬁcientNet-B0 parameters"
    )

    assert result["status"] == "MATCHED"


def test_exact_model_matching(retriever):

    result = retriever.retrieve(
        "EfficientNet-B70 parameters"
    )

    assert result["status"] == "NO_MATCH"


def test_unverified_reasoning_disabled(retriever):

    result = retriever.retrieve(
        "EfficientNet-B0 parameters"
    )

    assert not result[
        "eligible_for_numerical_reasoning"
    ]


def test_deleted_source(retriever):

    path = (
        retriever.pdf_directory
        / "EfficientNet_2019.pdf"
    )

    path.unlink()

    result = retriever.retrieve(
        "EfficientNet-B0 parameters"
    )

    assert result["status"] == "NO_MATCH"
    assert result["stale_records_excluded"] == 8


def test_modified_source(retriever):

    path = (
        retriever.pdf_directory
        / "EfficientNet_2019.pdf"
    )

    path.write_bytes(b"modified source")

    result = retriever.retrieve(
        "EfficientNet-B0 parameters"
    )

    assert result["status"] == "NO_MATCH"
    assert result["stale_records_excluded"] == 8


def test_empty_question(retriever):

    result = retriever.retrieve("")

    assert result["status"] == "NO_MATCH"


def test_no_metric(retriever):

    result = retriever.retrieve(
        "Explain EfficientNet-B0"
    )

    assert result["status"] == "NO_MATCH"