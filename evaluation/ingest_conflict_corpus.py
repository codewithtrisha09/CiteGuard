import sys
import json

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.pdf_parser import parse_pdf
from src.chunker import create_chunks
from src.lite_retriever import LiteRetriever

CORPUS = ROOT / "evaluation/conflict_corpus"
OUTPUT = ROOT / "evaluation/conflict_processed"

OUTPUT.mkdir(parents=True, exist_ok=True)

records = []

for path in sorted(CORPUS.glob("*.pdf")):

    extracted = parse_pdf(path)
    records.extend(extracted)

    print(
        f"{path.name}: "
        f"{len(extracted)} extracted records"
    )

chunks = create_chunks(records)

chunks_path = OUTPUT / "chunks.json"

chunks_path.write_text(
    json.dumps(chunks, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

print("\n========== INGESTION SUMMARY ==========")

print("Documents:", len(list(CORPUS.glob("*.pdf"))))
print("Extracted records:", len(records))
print("Evidence chunks:", len(chunks))

for chunk in chunks:

    print("\n" + "=" * 60)
    print("Filename:", chunk["filename"])
    print("Page:", chunk["page_number"])
    print("Chunk ID:", chunk["chunk_id"])
    print("Text:", chunk["text"])

assert len({
    chunk["filename"] for chunk in chunks
}) == 8

assert len({
    chunk["chunk_id"] for chunk in chunks
}) == len(chunks)

retriever = LiteRetriever(chunks_path=chunks_path)

print("\nLite retriever initialization: PASS")
print("Isolated conflict corpus ingestion: PASS")
print("Saved chunks:", chunks_path)

