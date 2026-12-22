import pymupdf
from fastapi.responses import Response
from src.query_history import QueryHistory
from src.pdf_highlighter import render_highlighted_page
from fastapi.responses import Response

import threading

from pathlib import Path

from dotenv import load_dotenv

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    HTTPException
)

from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from src.document_service import DocumentService
from src.lite_retriever import LiteRetriever
from src.diverse_retriever import DiverseRetriever
from src.pipeline import CiteGuardPipeline


load_dotenv()

ROOT = Path(__file__).resolve().parent.parent

app = FastAPI(
    title="CiteGuard API",
    description="Evidence-grounded scientific document intelligence",
    version="2.0.0"
)

service = DocumentService(ROOT)
history = QueryHistory(ROOT / "storage/citeguard.db")

pipeline = None

application_lock = threading.RLock()


class QuestionRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    debug: bool = False


def get_pipeline():

    global pipeline

    if pipeline is None:

        retriever = LiteRetriever(
            chunks_path=service.chunks_path
        )

        retriever = DiverseRetriever(retriever)

        pipeline = CiteGuardPipeline(
            retriever=retriever,
            profile="lite"
        )

    return pipeline


@app.get("/health")
def health():

    return {
        "status": "ok",
        "version": "2.0.0",
        "profile": "lite"
    }


@app.get("/documents")
def documents():

    return service.list_documents()


@app.post("/documents/upload")
def upload_document(
    file: UploadFile = File(...)
):

    global pipeline

    with application_lock:

        try:

            content = file.file.read(
                service.MAX_FILE_SIZE + 1
            )

            result = service.upload(
                file.filename or "document.pdf",
                content
            )

            if result["status"] == "READY":
                pipeline = None

            return result

        except ValueError as error:

            raise HTTPException(
                status_code=400,
                detail=str(error)
            )


@app.delete("/documents/{document_id}")
def delete_document(document_id: str):

    global pipeline

    with application_lock:

        if not service.registry.get_document(document_id):

            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        result = service.delete(document_id)

        pipeline = None

        return result


@app.get("/documents/{document_id}/pdf")
def download_pdf(document_id: str):

    document = service.registry.get_document(
        document_id
    )

    if not document:

        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    path = service.pdf_dir / document["filename"]

    if not path.is_file():

        raise HTTPException(
            status_code=404,
            detail="PDF file missing."
        )

    return FileResponse(
        path,
        media_type="application/pdf",
        filename=document["filename"],
        content_disposition_type="inline"
    )


@app.post("/ask")
def ask(request: QuestionRequest):

    with application_lock:

        if not service.load_chunks():

            return {
                "status": "ABSTAINED",
                "answer": "Upload a document before asking questions.",
                "citations": []
            }

        result = get_pipeline().answer(
            request.question
        )

        history.add(request.question, result)

        if not request.debug:

            result.pop("retrieved_chunks", None)
            result.pop("verification", None)

        return result


@app.get("/stats")
def stats():

    with application_lock:

        documents = service.list_documents()
        chunks = service.load_chunks()

        return {
            "documents": len(documents),
            "pages": sum(
                d["page_count"] for d in documents
            ),
            "chunks": len(chunks),
            "table_chunks": sum(
                c["content_type"] == "table"
                for c in chunks
            ),
            "profile": "lite"
        }


@app.get("/history")
def get_history(limit: int = 50):
    return history.list(limit)


@app.delete("/history")
def clear_history():
    history.clear()
    return {"status": "CLEARED"}


@app.get("/documents/{document_id}/pages/{page_number}")
def render_page(document_id: str, page_number: int):

    with application_lock:

        document = service.registry.get_document(document_id)

        if document is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        path = service.pdf_dir / document["filename"]

        if not path.is_file():
            raise HTTPException(
                status_code=404,
                detail="PDF file missing."
            )

        with pymupdf.open(path) as pdf:

            if not 1 <= page_number <= len(pdf):
                raise HTTPException(
                    status_code=404,
                    detail="Page not found."
                )

            page = pdf[page_number - 1]

            pixmap = page.get_pixmap(
                matrix=pymupdf.Matrix(1.5, 1.5)
            )

            return Response(
                content=pixmap.tobytes("png"),
                media_type="image/png"
            )

# ==========================================
# V3 PDF EVIDENCE HIGHLIGHTING
# ==========================================

class HighlightRequest(BaseModel):

    quote: str = Field(
        min_length=1,
        max_length=10000
    )


@app.post("/documents/{document_id}/pages/{page_number}/highlight")
def highlight_page(
    document_id: str,
    page_number: int,
    request: HighlightRequest
):

    with application_lock:

        document = service.registry.get_document(
            document_id
        )

        if document is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        path = service.pdf_dir / document["filename"]

        if not path.is_file():
            raise HTTPException(
                status_code=404,
                detail="PDF file missing."
            )

        try:

            result = render_highlighted_page(
                pdf_path=path,
                page_number=page_number,
                quote=request.quote
            )

        except ValueError as error:

            raise HTTPException(
                status_code=400,
                detail=str(error)
            )

        return Response(
            content=result["image"],
            media_type="image/png",
            headers={
                "X-Highlight-Found": str(
                    result["highlight_found"]
                ).lower(),

                "X-Match-Method": result["match_method"],

                "X-Highlight-Regions": str(
                    result["regions"]
                )
            }
        )
