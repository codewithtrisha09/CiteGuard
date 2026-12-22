
import hashlib
import json
import os
import re
import threading
import tempfile

from pathlib import Path

import pymupdf

from src.pdf_parser import parse_pdf
from src.chunker import create_chunks
from src.document_registry import DocumentRegistry


class DocumentService:

    MAX_FILE_SIZE = 25 * 1024 * 1024
    MAX_PAGES = 200

    def __init__(self, root="."):

        self.root = Path(root).resolve()

        self.pdf_dir = self.root / "data/pdfs"
        self.processed_dir = self.root / "data/processed"

        self.pdf_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)

        self.chunks_path = self.processed_dir / "chunks.json"

        self.registry = DocumentRegistry(
            self.root / "storage/citeguard.db"
        )

        self.lock = threading.RLock()

    def sanitize_filename(self, filename):

        filename = Path(
            filename.replace("\\", "/")
        ).name

        filename = re.sub(
            r"[^a-zA-Z0-9_.-]",
            "_",
            filename
        )

        if not filename.lower().endswith(".pdf"):
            raise ValueError("Only PDF files are accepted.")

        if filename.startswith("."):
            raise ValueError("Invalid filename.")

        return filename

    def load_chunks(self):

        if not self.chunks_path.exists():
            return []

        return json.loads(
            self.chunks_path.read_text(encoding="utf-8")
        )

    def save_chunks(self, chunks):

        fd, temporary = tempfile.mkstemp(
            dir=self.processed_dir,
            suffix=".tmp"
        )

        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:

                json.dump(
                    chunks,
                    f,
                    ensure_ascii=False,
                    indent=2
                )

            os.replace(temporary, self.chunks_path)

        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)

    def validate_pdf(self, content):

        if not content:
            raise ValueError("Empty file.")

        if len(content) > self.MAX_FILE_SIZE:
            raise ValueError("PDF exceeds the 25 MB limit.")

        if not content.startswith(b"%PDF-"):
            raise ValueError("Invalid PDF file signature.")

        try:
            with pymupdf.open(
                stream=content,
                filetype="pdf"
            ) as doc:

                if doc.needs_pass:
                    raise ValueError(
                        "Password-protected PDFs are unsupported."
                    )

                if len(doc) == 0:
                    raise ValueError("PDF has no pages.")

                if len(doc) > self.MAX_PAGES:
                    raise ValueError(
                        "PDF exceeds the 200-page limit."
                    )

                page_count = len(doc)

                has_text = any(
                    page.get_text().strip()
                    for page in doc
                )

                if not has_text:
                    raise ValueError(
                        "No extractable text. OCR is not supported."
                    )

                return page_count

        except ValueError:
            raise

        except Exception as error:
            raise ValueError(
                f"Unreadable PDF: {error}"
            ) from error

    def upload(self, filename, content):

        with self.lock:

            filename = self.sanitize_filename(filename)

            page_count = self.validate_pdf(content)

            digest = hashlib.sha256(content).hexdigest()

            existing_documents = self.registry.list_documents()

            for document in existing_documents:

                if document["sha256"] == digest:

                    return {
                        "status": "DUPLICATE",
                        "document": document
                    }

                if document["filename"] == filename:
                    raise ValueError(
                        "A different PDF already uses this filename."
                    )

            destination = self.pdf_dir / filename

            if destination.exists():
                raise ValueError("Destination file already exists.")

            old_chunks = self.load_chunks()

            document = None

            try:

                destination.write_bytes(content)

                document = self.registry.register(
                    destination,
                    page_count
                )

                self.registry.update_status(
                    document["id"],
                    "PROCESSING"
                )

                records = parse_pdf(destination)

                new_chunks = create_chunks(records)

                if not new_chunks:
                    raise ValueError(
                        "No usable evidence chunks extracted."
                    )

                combined = old_chunks + new_chunks

                ids = [c["chunk_id"] for c in combined]

                if len(ids) != len(set(ids)):
                    raise ValueError("Duplicate chunk IDs detected.")

                self.save_chunks(combined)

                self.registry.update_status(
                    document["id"],
                    "READY"
                )

                return {
                    "status": "READY",
                    "document": self.registry.get_document(
                        document["id"]
                    ),
                    "new_chunks": len(new_chunks),
                    "total_chunks": len(combined),
                    "full_index_rebuild_required": True
                }

            except Exception:

                self.save_chunks(old_chunks)

                if document:
                    self.registry.delete(document["id"])

                destination.unlink(missing_ok=True)

                raise

    def delete(self, document_id):

        with self.lock:

            document = self.registry.get_document(
                document_id
            )

            if document is None:
                raise ValueError("Document not found.")

            path = self.pdf_dir / document["filename"]

            old_chunks = self.load_chunks()

            remaining = [
                c for c in old_chunks
                if c["filename"] != document["filename"]
            ]

            backup = path.with_name(
                path.name + ".deleting"
            )

            if backup.exists():
                raise RuntimeError(
                    "Unresolved previous deletion."
                )

            if path.exists():
                path.rename(backup)

            try:

                self.save_chunks(remaining)

                if not self.registry.delete(document_id):
                    raise RuntimeError(
                        "Registry deletion failed."
                    )

            except Exception:

                self.save_chunks(old_chunks)

                if backup.exists():
                    backup.rename(path)

                raise

            backup.unlink(missing_ok=True)

            return {
                "status": "DELETED",
                "filename": document["filename"],
                "removed_chunks": (
                    len(old_chunks) - len(remaining)
                ),
                "remaining_chunks": len(remaining),
                "full_index_rebuild_required": True
            }

    def list_documents(self):

        return self.registry.list_documents()
