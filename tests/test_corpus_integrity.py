
import json

import pymupdf
import pytest

from src.document_service import DocumentService
from src.registry_initializer import initialize_registry
from src.corpus_integrity import check_corpus_integrity


@pytest.fixture
def service(tmp_path):

    pdf_dir = tmp_path / "data/pdfs"
    processed = tmp_path / "data/processed"

    pdf_dir.mkdir(parents=True)
    processed.mkdir(parents=True)

    with pymupdf.open() as pdf:

        page = pdf.new_page()

        page.insert_text(
            (50, 100),
            "Model Alpha achieved 92.5% accuracy."
        )

        pdf.save(pdf_dir / "research.pdf")

    (processed / "chunks.json").write_text(
        json.dumps([
            {
                "filename": "research.pdf",
                "page_number": 1,
                "text": "Model Alpha achieved 92.5% accuracy."
            }
        ]),
        encoding="utf-8"
    )

    initialize_registry(tmp_path)

    return DocumentService(tmp_path)


def test_valid_corpus(service):

    result = check_corpus_integrity(service)

    assert result["valid"]
    assert result["checked_documents"] == 1


def test_missing_pdf(service):

    path = service.pdf_dir / "research.pdf"

    path.unlink()

    result = check_corpus_integrity(service)

    assert not result["valid"]


def test_modified_pdf(service):

    path = service.pdf_dir / "research.pdf"

    with pymupdf.open() as pdf:

        page = pdf.new_page()

        page.insert_text(
            (50, 100),
            "Different experimental evidence."
        )

        pdf.save(path)

    result = check_corpus_integrity(service)

    assert not result["valid"]


def test_failed_document(service):

    document = service.registry.list_documents()[0]

    service.registry.update_status(
        document["id"],
        "FAILED"
    )

    result = check_corpus_integrity(service)

    assert not result["valid"]


def test_unregistered_document(service):

    document = service.registry.list_documents()[0]

    service.registry.delete(document["id"])

    result = check_corpus_integrity(service)

    assert not result["valid"]


def test_empty_corpus(service):

    service.save_chunks([])

    result = check_corpus_integrity(service)

    assert result["valid"]
    assert result["checked_documents"] == 0
