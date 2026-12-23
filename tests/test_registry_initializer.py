
import json

import pymupdf
import pytest

from src.registry_initializer import initialize_registry
from src.document_registry import DocumentRegistry


@pytest.fixture
def project(tmp_path):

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

    return tmp_path


def test_fresh_registry(project):

    report = initialize_registry(project)

    assert report["registered"] == 1
    assert report["ready"] == 1
    assert report["errors"] == []


def test_idempotent_initialization(project):

    initialize_registry(project)

    report = initialize_registry(project)

    assert report["registered"] == 0
    assert report["existing"] == 1


def test_registry_persistence(project):

    initialize_registry(project)

    registry = DocumentRegistry(
        project / "storage/citeguard.db"
    )

    documents = registry.list_documents()

    assert len(documents) == 1
    assert documents[0]["status"] == "READY"


def test_unprocessed_pdf(project):

    path = project / "data/processed/chunks.json"

    path.write_text("[]", encoding="utf-8")

    report = initialize_registry(project)

    assert report["ready"] == 0
    assert report["unprocessed"] == 1


def test_missing_chunk_file(project):

    path = project / "data/processed/chunks.json"

    path.unlink()

    report = initialize_registry(project)

    assert report["unprocessed"] == 1


def test_invalid_pdf(project):

    path = project / "data/pdfs/invalid.pdf"

    path.write_bytes(b"Not a valid PDF")

    report = initialize_registry(project)

    assert len(report["errors"]) == 1
    assert report["ready"] == 1


def test_empty_project(tmp_path):

    report = initialize_registry(tmp_path)

    assert report["discovered"] == 0
    assert report["errors"] == []


def test_changed_pdf_detected(project):

    initialize_registry(project)

    path = project / "data/pdfs/research.pdf"

    with pymupdf.open() as pdf:

        page = pdf.new_page()

        page.insert_text(
            (50, 100),
            "Modified scientific evidence."
        )

        pdf.save(path)

    report = initialize_registry(project)

    assert len(report["errors"]) == 1
    assert report["ready"] == 0

    registry = DocumentRegistry(
        project / "storage/citeguard.db"
    )

    assert registry.list_documents()[0]["status"] == "FAILED"
