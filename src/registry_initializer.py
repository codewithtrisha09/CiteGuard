
import hashlib
import json
from pathlib import Path

import pymupdf

from src.document_registry import DocumentRegistry


def initialize_registry(root="."):

    root = Path(root).resolve()

    pdf_dir = root / "data/pdfs"
    chunks_path = root / "data/processed/chunks.json"

    registry = DocumentRegistry(
        root / "storage/citeguard.db"
    )

    report = {
        "discovered": 0,
        "registered": 0,
        "existing": 0,
        "ready": 0,
        "unprocessed": 0,
        "errors": []
    }

    pdf_dir.mkdir(parents=True, exist_ok=True)

    chunks = []

    if chunks_path.exists():

        chunks = json.loads(
            chunks_path.read_text(encoding="utf-8")
        )

    represented_files = {
        chunk["filename"] for chunk in chunks
    }

    existing = {
        doc["filename"]: doc
        for doc in registry.list_documents()
    }

    for path in sorted(pdf_dir.iterdir()):

        if not path.is_file():
            continue

        if path.suffix.lower() != ".pdf":
            continue

        report["discovered"] += 1

        try:

            digest = hashlib.sha256(
                path.read_bytes()
            ).hexdigest()

            with pymupdf.open(path) as pdf:

                if pdf.needs_pass:
                    raise ValueError(
                        "Password-protected PDF."
                    )

                page_count = len(pdf)

                if page_count == 0:
                    raise ValueError("Empty PDF.")

            if path.name in existing:

                document = existing[path.name]

                if document["sha256"] != digest:

                    registry.update_status(
                        document["id"],
                        "FAILED"
                    )

                    raise ValueError(
                        "PDF contents changed. "
                        "Reprocessing required."
                    )

                report["existing"] += 1

            else:

                document = registry.register(
                    path,
                    page_count
                )

                if document["filename"] != path.name:

                    raise ValueError(
                        "Duplicate PDF content."
                    )

                report["registered"] += 1

            if path.name in represented_files:

                registry.update_status(
                    document["id"],
                    "READY"
                )

                report["ready"] += 1

            else:

                registry.update_status(
                    document["id"],
                    "REGISTERED"
                )

                report["unprocessed"] += 1

        except Exception as error:

            report["errors"].append({
                "filename": path.name,
                "error": str(error)
            })
        discovered_names = {
        path.name
        for path in pdf_dir.iterdir()
        if path.is_file()
        and path.suffix.lower() == ".pdf"
    }

    for document in registry.list_documents():

        if document["filename"] not in discovered_names:

            registry.update_status(
                document["id"],
                "FAILED"
            )

            report["errors"].append({
                "filename": document["filename"],
                "error": "Original PDF is missing."
            })

    return report
