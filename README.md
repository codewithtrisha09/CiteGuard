## CiteGuard V2 — End-to-End Research Intelligence Platform

V2 extends the original evidence-grounded RAG pipeline into a locally runnable full-stack research application.

### New Features

- Streamlit research workspace
- FastAPI REST backend
- SQLite document registry and persistent query history
- Dynamic PDF upload, validation and deletion
- SHA-256 duplicate detection
- Automatic lightweight retrieval refresh
- Interactive original PDF page viewer
- Document-diverse retrieval
- Lite, Standard and Full execution profiles
- Resource-efficient BM25 retrieval without PyTorch or FAISS
- Live corpus and response analytics

### Running the Application

Recommended environment: Python 3.11.

Install lightweight dependencies:

```bash
python -m pip install -r requirements-lite.txt
```

Create a `.env` file using `.env.example` and configure your Gemini API key.

Start the backend:

```bash
python -m uvicorn api.app:app --host 127.0.0.1 --port 8000
```

In a separate terminal, start the frontend:

```bash
python -m streamlit run frontend/app.py --server.address 127.0.0.1
```

Open http://127.0.0.1:8501 in your browser.

API documentation: http://127.0.0.1:8000/docs

### V2 Validation

- 48 automated tests passed across development test suites.
- Lightweight dependency isolation verified.
- Local CLI and web-based question answering verified.
- PDF page rendering verified.
- Six final QA acceptance checks completed.
- Dynamic document processing and deletion tested.

### Limitations

The quantitative 40-question benchmark results reported above belong to V1. V2 has undergone functional and smoke testing but has not yet received a complete comparative benchmark.

External LLM availability may affect response latency. Cross-document evidence coverage remains an area for improvement.

The application is designed for local, single-user execution and does not currently provide production authentication or multi-user isolation.