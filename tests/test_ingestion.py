import json
from pathlib import Path
 
import pymupdf
import pytest
 
 
CHUNKS_PATH = Path("data/processed/chunks.json")
PDF_DIR = Path("data/pdfs")
 
 
@pytest.fixture(scope="module")
def chunks():
    assert CHUNKS_PATH.exists(), "Run ingest.py first"
 
    with CHUNKS_PATH.open(encoding="utf-8") as file:
        return json.load(file)
 
 
def test_chunks_exist(chunks):
    assert len(chunks) > 0
 
 
def test_unique_chunk_ids(chunks):
    ids = [c["chunk_id"] for c in chunks]
    assert len(ids) == len(set(ids))
 
 
def test_required_metadata(chunks):
    required = {
        "chunk_id",
        "filename",
        "page_number",
        "section_title",
        "content_type",
        "text",
        "bounding_boxes"
    }
 
    for chunk in chunks:
        assert required.issubset(chunk)
 
 
def test_no_empty_chunks(chunks):
    for chunk in chunks:
        assert chunk["text"].strip()
 
 
def test_source_files_exist(chunks):
    for chunk in chunks:
        assert (PDF_DIR / chunk["filename"]).is_file()
 
 
def test_valid_page_numbers(chunks):
    page_counts = {}
 
    for chunk in chunks:
        filename = chunk["filename"]
 
        if filename not in page_counts:
            with pymupdf.open(PDF_DIR / filename) as doc:
                page_counts[filename] = len(doc)
 
        assert (
            1 <= chunk["page_number"]
<= page_counts[filename]
        )
 
 
def test_all_documents_represented(chunks):
    expected = {
        p.name for p in PDF_DIR.glob("*.pdf")
    }
 
    actual = {c["filename"] for c in chunks}
 
    assert expected == actual
 
 
def test_table_chunks_exist(chunks):
    assert any(
        c["content_type"] == "table"
        for c in chunks
    )
 
 
def test_table_headers_preserved(chunks):
    for chunk in chunks:
        if chunk["content_type"] == "table":
            assert "Table headers:" in chunk["text"]
 
 
def test_paragraph_chunk_size(chunks):
    for chunk in chunks:
        if chunk["content_type"] == "paragraph":
            assert len(chunk["text"].split()) <= 220


