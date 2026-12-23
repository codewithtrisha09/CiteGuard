
import hashlib
from pathlib import Path


def check_corpus_integrity(service):

    documents = service.registry.list_documents()
    chunks = service.load_chunks()

    registered = {
        document["filename"]: document
        for document in documents
    }

    errors = []

    for filename in sorted({
        chunk["filename"] for chunk in chunks
    }):

        document = registered.get(filename)

        if document is None:

            errors.append({
                "filename": filename,
                "error": "Document is not registered."
            })

            continue

        if document["status"] != "READY":

            errors.append({
                "filename": filename,
                "error": "Document is not ready."
            })

            continue

        path = service.pdf_dir / filename

        if not path.is_file():

            errors.append({
                "filename": filename,
                "error": "Original PDF is missing."
            })

            continue

        digest = hashlib.sha256(
            path.read_bytes()
        ).hexdigest()

        if digest != document["sha256"]:

            errors.append({
                "filename": filename,
                "error": "PDF contents have changed."
            })

    return {
        "valid": not errors,
        "checked_documents": len({
            chunk["filename"] for chunk in chunks
        }),
        "errors": errors
    }
