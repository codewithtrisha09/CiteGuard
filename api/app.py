import pymupdf
import time
import os
import hashlib
import logging
from src.structured_answer import try_structured_answer
from src.numerical_reasoner import NumericalReasoner
from src.numerical_answer import try_numerical_answer
from src.numerical_query_parser import parse_numerical_query
from src.table_retriever import TableRetriever
from src.registry_initializer import initialize_registry
from src.corpus_integrity import check_corpus_integrity
from src.answer_cache import (
    AnswerCache,
    build_cache_key,
    corpus_fingerprint
)
from fastapi.responses import FileResponse, Response
from src.query_history import QueryHistory
from src.pdf_highlighter import render_highlighted_page
from src.query_rewriter import rewrite_question


import threading

from pathlib import Path

from dotenv import load_dotenv

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    HTTPException
)

from pydantic import BaseModel, Field

from src.document_service import DocumentService
from src.expanded_lite_retriever import ExpandedLiteRetriever
from src.diverse_retriever import DiverseRetriever
from src.monitoring import MonitoringMiddleware, record_answer


load_dotenv()

ROOT = Path(__file__).resolve().parent.parent

app = FastAPI(
    title="CiteGuard API",
    description="Evidence-grounded scientific document intelligence",
    version="3.0.0-dev"
)

app.add_middleware(MonitoringMiddleware)

from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from src.auth import AuthStore

AUTH = AuthStore(ROOT / "storage/auth.db")
bearer = HTTPBearer(auto_error=False)
application_lock = threading.RLock()

class Credentials(BaseModel):
    username: str = Field(min_length=3, max_length=40)
    password: str = Field(min_length=1, max_length=128)


def authenticated(credentials: HTTPAuthorizationCredentials = Depends(bearer)):
    uid = AUTH.resolve(credentials.credentials) if credentials else None
    if uid is None:
        raise HTTPException(401, "Authentication required", headers={"WWW-Authenticate": "Bearer"})
    return uid


class Workspace:
    def __init__(self, uid):
        self.root = ROOT / "storage/workspaces" / uid
        self.service = DocumentService(self.root)
        db = self.root / "storage/citeguard.db"
        self.history = QueryHistory(db)
        self.answer_cache = AnswerCache(db_path=db, ttl_seconds=86400)


def workspace(uid: str = Depends(authenticated)):
    return Workspace(uid)


@app.post("/auth/register", status_code=201)
def register(request: Credentials):
    try:
        AUTH.register(request.username, request.password)
    except ValueError as error:
        raise HTTPException(400, str(error)) from None
    return {"status": "REGISTERED"}


@app.post("/auth/login")
def login(request: Credentials):
    token = AUTH.login(request.username, request.password)
    if token is None:
        raise HTTPException(401, "Invalid credentials")
    return {"access_token": token, "token_type": "bearer", "expires_in": 28800}


@app.get("/auth/me")
def me(uid: str = Depends(authenticated)):
    return {"user_id": uid}


@app.post("/auth/logout")
def logout(credentials: HTTPAuthorizationCredentials = Depends(bearer), uid: str = Depends(authenticated)):
    AUTH.revoke(credentials.credentials)
    return {"status": "LOGGED_OUT"}


class ConversationTurn(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    resolved_question: str = Field(
        min_length=1,
        max_length=2000
    )


class QuestionRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    debug: bool = False

    conversation_history: list[ConversationTurn] = Field(
        default_factory=list,
        max_length=5
    )

def get_pipeline(service):
    from src.pipeline import CiteGuardPipeline
    retriever = DiverseRetriever(ExpandedLiteRetriever(chunks_path=service.chunks_path))
    pipeline = CiteGuardPipeline(retriever=retriever, profile="lite")
    try:
        pipeline.table_retriever = TableRetriever(
            evidence_path=ROOT / "storage/table_evidence.json", pdf_directory=service.pdf_dir)
    except Exception:
        pipeline.table_retriever = None
    return pipeline


@app.get("/health")
def health():

    return {
        "status": "ok",
        "version": "3.0.0-dev",
        "profile": "lite"
    }


@app.get("/documents")
def documents(ws: Workspace = Depends(workspace)):

    service, history, answer_cache = ws.service, ws.history, ws.answer_cache
    return service.list_documents()


@app.post("/documents/upload")
def upload_document(
    file: UploadFile = File(...), ws: Workspace = Depends(workspace)):

    service, history, answer_cache = ws.service, ws.history, ws.answer_cache

    with application_lock:

        try:

            content = file.file.read(
                service.MAX_FILE_SIZE + 1
            )

            result = service.upload(
                file.filename or "document.pdf",
                content
            )

            return result

        except ValueError as error:

            raise HTTPException(
                status_code=400,
                detail=str(error)
            )


@app.delete("/documents/{document_id}")
def delete_document(document_id: str, ws: Workspace = Depends(workspace)):

    service, history, answer_cache = ws.service, ws.history, ws.answer_cache

    with application_lock:

        if not service.registry.get_document(document_id):

            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        result = service.delete(document_id)


        return result


@app.get("/documents/{document_id}/pdf")
def download_pdf(document_id: str, ws: Workspace = Depends(workspace)):

    service, history, answer_cache = ws.service, ws.history, ws.answer_cache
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

    return Response(content=path.read_bytes(), media_type="application/pdf", headers={"Cache-Control": "no-store"})
def pipeline_fingerprint():

    files = [
        ROOT / "config.py",
        *sorted((ROOT / "src").glob("*.py"))
    ]

    digest = hashlib.sha256()

    for path in files:

        if path.is_file():

            digest.update(
                path.name.encode("utf-8")
            )

            digest.update(path.read_bytes())

    return digest.hexdigest()


@app.post("/ask")
def ask(request: QuestionRequest, ws: Workspace = Depends(workspace)):
    result = _ask(request, ws)
    record_answer(result)
    return result


def _ask(request: QuestionRequest, ws: Workspace):

    service, history, answer_cache = ws.service, ws.history, ws.answer_cache
    started = time.perf_counter()

    with application_lock:
        integrity = check_corpus_integrity(service)

        if not integrity["valid"]:

            return {
                "status": "ERROR",
                "answer": (
                    "Document integrity check failed. "
                    "One or more indexed documents are "
                    "missing, modified, or unavailable. "
                    "Reprocessing is required."
                ),
                "citations": [],
                "integrity_errors": integrity["errors"],
                "cache_hit": False,
                "latency_seconds": round(
                    time.perf_counter() - started,
                    6
                )
            }

        if not service.load_chunks():

            return {
                "status": "ABSTAINED",
                "answer": "Upload a document before asking questions.",
                "citations": [],
                "cache_hit": False,
                "latency_seconds": 0
            }

        conversation = [turn.model_dump() for turn in request.conversation_history]
        rewrite = rewrite_question(request.question, conversation)
        resolved_question = rewrite["resolved_question"]

        if rewrite["requires_clarification"]:
            result = {
                "status": "AMBIGUOUS",
                "answer": (
                    "Your question requires additional context. "
                    "Please specify the architecture and the "
                    "information you would like to know."
                ),
                "citations": [],
                "cache_hit": False,
                "query_rewrite": rewrite,
                "latency_seconds": round(time.perf_counter() - started, 6)
            }
            history.add(request.question, result)
            return result

        # V3: deterministic reasoning before lookup, cache and LLM.
        numerical = None
        if parse_numerical_query(resolved_question) is not None:
            try:
                numerical = try_numerical_answer(
                    resolved_question,
                    NumericalReasoner(
                        evidence_path=ROOT / "storage/table_evidence.json",
                        pdf_directory=service.pdf_dir
                    )
                )
            except Exception:
                logging.getLogger(__name__).exception("Numerical evidence unavailable")
                numerical = {
                    "status": "ABSTAINED",
                    "answer": "Verified numerical evidence is unavailable.",
                    "answer_method": "DETERMINISTIC_NUMERICAL_REASONING",
                    "citations": [],
                    "usage": {"api_calls": 0, "input_tokens": 0, "output_tokens": 0}
                }
        if numerical is not None:
            numerical["query_rewrite"] = rewrite
            numerical["cache_hit"] = False
            numerical["latency_seconds"] = round(time.perf_counter() - started, 6)
            history.add(request.question, numerical)
            return numerical

        # V3: Verified scientific table lookup before LLM and cache.
        try:
            table_lookup = TableRetriever(
                evidence_path=ROOT / "storage/table_evidence.json",
                pdf_directory=service.pdf_dir
            )
            structured = try_structured_answer(
                resolved_question,
                table_lookup
            )
        except Exception:
            logging.getLogger(__name__).exception(
                "Structured lookup unavailable"
            )
            structured = None

        if structured is not None:
            structured["query_rewrite"] = rewrite
            structured["cache_hit"] = False
            structured["latency_seconds"] = round(
                time.perf_counter() - started, 6
            )
            history.add(request.question, structured)
            return structured

        active_pipeline = get_pipeline(service)

        model = getattr(
            active_pipeline.llm,
            "model",
            os.getenv("GEMINI_MODEL", "unknown")
        )

        fallback_model = getattr(
            active_pipeline.llm,
            "fallback_model",
            os.getenv("GEMINI_FALLBACK_MODEL", "")
        )

        cache_key = build_cache_key(
            question=resolved_question,
            corpus_hash=corpus_fingerprint(
                service.chunks_path
            ),
            model=model,
            profile="lite",
            configuration={
                "pipeline_fingerprint": pipeline_fingerprint(),
                "table_evidence_hash": (
                    hashlib.sha256((ROOT / "storage/table_evidence.json").read_bytes()).hexdigest()
                    if (ROOT / "storage/table_evidence.json").is_file() else "missing"
                ),
                "fallback_model": fallback_model,
                "retrieval_mode": active_pipeline.mode,
                "debug": request.debug,
                "conversation": conversation
            }
        )

        # Check for a previously verified answer.
        cached = answer_cache.get(cache_key)

        if cached is not None:

            cached["original_latency_seconds"] = (
                cached.get("latency_seconds", 0)
            )

            cached["cache_hit"] = True
            cached["query_rewrite"] = rewrite

            cached["latency_seconds"] = round(
                time.perf_counter() - started,
                6
            )

            cached["usage"] = {
                "api_calls": 0,
                "input_tokens": 0,
                "output_tokens": 0
            }

            history.add(request.question, cached)

            return cached

        # Cache miss: execute the full RAG pipeline.
        result = active_pipeline.answer(
            resolved_question
        )

        result["cache_hit"] = False
        result["query_rewrite"] = rewrite

        if not request.debug:

            result.pop("retrieved_chunks", None)
            result.pop("verification", None)

        result["latency_seconds"] = round(
            time.perf_counter() - started,
            6
        )

        # Only supported answers with valid citations
        # are accepted by AnswerCache.put().
        answer_cache.put(cache_key, result)

        history.add(request.question, result)

        return result



@app.get("/stats")
def stats(ws: Workspace = Depends(workspace)):

    service, history, answer_cache = ws.service, ws.history, ws.answer_cache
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
def get_history(limit: int = 50, ws: Workspace = Depends(workspace)):
    service, history, answer_cache = ws.service, ws.history, ws.answer_cache
    return history.list(limit)


@app.delete("/history")
def clear_history(ws: Workspace = Depends(workspace)):

    service, history, answer_cache = ws.service, ws.history, ws.answer_cache
    with application_lock:

        history.clear()
        answer_cache.clear()

        return {"status": "CLEARED"}


@app.get("/documents/{document_id}/pages/{page_number}")
def render_page(document_id: str, page_number: int, ws: Workspace = Depends(workspace)):

    service, history, answer_cache = ws.service, ws.history, ws.answer_cache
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
    request: HighlightRequest, ws: Workspace = Depends(workspace)):

    service, history, answer_cache = ws.service, ws.history, ws.answer_cache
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
@app.get("/cache/stats")
def cache_stats(ws: Workspace = Depends(workspace)):

    service, history, answer_cache = ws.service, ws.history, ws.answer_cache
    with application_lock:

        return answer_cache.stats()


@app.delete("/cache")
def clear_answer_cache(ws: Workspace = Depends(workspace)):

    service, history, answer_cache = ws.service, ws.history, ws.answer_cache
    with application_lock:

        answer_cache.clear()

        return {
            "status": "CACHE_CLEARED"
        }
@app.get("/registry/status")
def registry_status(ws: Workspace = Depends(workspace)):

    service, history, answer_cache = ws.service, ws.history, ws.answer_cache
    with application_lock:

        return {
            "startup_report": None,
            "integrity": check_corpus_integrity(
                service
            )
        }
