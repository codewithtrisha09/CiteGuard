# 🛡️ CiteGuard

### Evidence-Grounded Scientific Document Intelligence Platform

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi)
![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-FF4B4B?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-LLM-4285F4?logo=google)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite)
![FAISS](https://img.shields.io/badge/FAISS-Vector_Search-orange)
![Tests](https://img.shields.io/badge/V3_Regression_Tests-147_Passed-brightgreen)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Docker CI](https://github.com/codewithtrisha09/CiteGuard/actions/workflows/docker-ci.yml/badge.svg?branch=development/v3)
![Version](https://img.shields.io/badge/Version-3.0--release--candidate-blueviolet)
![V3 Progress](https://img.shields.io/badge/V3_Progress-10%2F11-brightgreen)

**Retrieve. Verify. Cite.**

CiteGuard is an end-to-end Retrieval-Augmented Generation (RAG) platform designed for reliable scientific document question answering.

Unlike conventional PDF chatbots, CiteGuard prioritizes evidence-grounded responses, verifiable citations, explicit abstention, ambiguity handling, conflict detection, and measurable reliability.

The system combines scientific PDF processing, resource-aware information retrieval, structured LLM generation, deterministic citation validation, semantic evidence verification, and an interactive research workspace.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Key Results](#key-results)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Reliability Pipeline](#reliability-pipeline)
- [Execution Profiles](#execution-profiles)
- [Technology Stack](#technology-stack)
- [Research Dataset](#research-dataset)
- [Installation](#installation)
- [Running the Application](#running-the-application)
- [Example Queries](#example-queries)
- [API Reference](#api-reference)
- [Experimental Evaluation](#experimental-evaluation)
- [Failure Analysis](#failure-analysis)
- [Testing](#testing)
- [Project Structure](#project-structure)
- [V3 Development](#v3--advanced-research-intelligence-platform)
- [Version History](#version-history)
- [Limitations](#limitations)
- [Future Roadmap](#future-roadmap)
- [Security and Privacy](#security-and-privacy)

---

## Project Overview

Scientific documents contain complex terminology, mathematical expressions, multi-column layouts, structured tables, and results reported under different experimental conditions.

Traditional LLM-based document assistants may:

- Generate unsupported scientific claims.
- Fabricate citations or page numbers.
- Misinterpret numerical results.
- Ignore conflicting evidence.
- Answer questions outside the available document corpus.
- Fail to retrieve evidence from multiple documents.

CiteGuard addresses these challenges through a multi-stage retrieval and verification architecture.

Accepted RAG claims must be associated with retrieved evidence and supporting quotations. Supported local table lookups instead use audited numerical cells and source coordinates. When evidence is insufficient or cannot be verified, the system explicitly abstains rather than presenting an unsupported answer.

---

## Key Results

The original V1 pipeline was evaluated on eight computer vision research papers using a 40-question benchmark.

| Metric | Result |
|---|---:|
| Research documents | 8 |
| PDF pages | 103 |
| Extracted words | 64,299 |
| Evidence chunks | 473 |
| Table chunks | 47 |
| Best source Recall@5 | **96.55%** |
| Baseline QA status accuracy | **82.50%** |
| Original-page quotation match | **100% (58/58)** |
| Citation ID validity | **100%** |
| Abstention recall | **100%** |
| Abstention precision | 66.67% |
| Ambiguity status accuracy | **100%** |
| Table-question status accuracy | **100%** |
| Representative answer correctness | **5/5** |
| Comparative retrieval experiments | 116 |
| V2 development tests passed | **48** |

> The quantitative benchmark results above belong to V1. V2 extends the system into a full-stack application and has undergone functional testing and smoke testing. A complete post-upgrade benchmark remains future work.

---

### V3 numerical highlights

| Metric | Result |
|---|---:|
| Numerical benchmark agreement | 12/12 |
| Mean local engine latency | 6.224 ms |
| Table and numerical regression tests | 109/109 (separate runs) |
| External LLM calls for benchmark | 0 |

These results apply only to the verified EfficientNet scope.

### V3 conflict evaluation highlights

| Metric | Result |
|---|---:|
| Synthetic PDF fixtures | 8 |
| Strict benchmark passes | 5/6 (83.33%) |
| Genuine conflicts detected | 1/1 |
| False conflicts | 0 |
| Original PDF quotation audit | 10/10 |

These results describe a small controlled synthetic benchmark, not corpus-wide conflict accuracy.

### V3 release-candidate highlights

| Metric | Recorded result |
|---|---:|
| Selected combined regression suite | **147/147 in 12.54s** |
| Authentication and isolation tests | 6/6 |
| Scientific expansion and Lite retrieval tests | 29/29 |
| Diverse expanded retrieval Source Recall@5 | 96.55% |
| Source-recall regressions on development corpus | 0/29 |
| Query expansion retrieval experiments | 116 |
| Unseen Transformer paper, first attempt | 7/8 (87.5%) |
| Previously missed parameter query after upgrade | SUPPORTED, 213M |
| Latest Docker CI (run #5) | Passed in 1m 43s |
| Live request tracing | X-Request-ID returned |

These results come from different scoped experiments, not a single end-to-end accuracy benchmark.

## Key Features

### Document Intelligence

- Dynamic multi-document PDF uploads.
- Scientific text, heading, and table extraction.
- Structure-aware document chunking.
- Filename, page number, and section metadata preservation.
- SHA-256 duplicate document detection.
- PDF validation and document removal.
- Persistent SQLite document registry.
- Automatic Lite retrieval refresh after corpus changes.

### Advanced Retrieval

- Lightweight BM25 keyword retrieval.
- MiniLM sentence embeddings.
- FAISS vector similarity search.
- Hybrid dense and sparse retrieval.
- Reciprocal Rank Fusion (RRF).
- Cross-encoder reranking.
- Multi-part query decomposition.
- Document-diverse evidence selection.
- Resource-aware execution profiles.
- Scientific terminology expansion and sparse rank fusion in the authenticated Lite web API.

### Reliable Generation

- Structured Gemini responses using Pydantic schemas.
- Evidence-grounded answer generation.
- Deterministic citation identifier validation.
- Supporting quotation verification.
- Safe citation identifier normalization.
- Controlled citation regeneration.
- Semantic claim verification.
- Explicit abstention.
- Ambiguity detection.
- Cross-document conflict detection.

### Verified Numerical Intelligence

- Local calculations and model ranking using audited scientific table evidence.
- Calculation traces, source citations and explicit constraint handling.
- Zero external LLM calls for supported numerical templates.

### Full-Stack Application

- Interactive Streamlit research workspace.
- FastAPI REST backend.
- Persistent SQLite query history.
- Original PDF page viewer.
- Expandable source evidence cards.
- Dynamic document management.
- Corpus statistics.
- Response status and latency analytics.
- Lightweight local execution without PyTorch or FAISS.
- Account registration, expiring bearer sessions and isolated research workspaces.
- Operator-side structured request, provider and answer-outcome logging.

---

## System Architecture

The following diagram describes the V2 core; V3 extensions are shown in the dedicated development section below.

```mermaid
flowchart TD
    U[User] --> UI[Streamlit Research Workspace]
    UI <--> API[FastAPI REST Backend]

    API --> DM[Document Management Service]
    DM --> PV[PDF Validation and SHA-256 Deduplication]
    PV --> PP[Scientific PDF Parsing]
    PP --> SC[Structure-Aware Chunking]
    SC --> CS[(Evidence Chunk Store)]

    DM --> DB[(SQLite Document Registry)]
    API --> QH[(SQLite Query History)]

    API --> QA[Query Analysis and Decomposition]
    QA --> RE[Resource-Aware Retrieval Engine]

    CS --> RE

    RE --> L[Lite - BM25]
    RE --> S[Standard - Dense and Sparse]
    RE --> F[Full - Hybrid and Reranking]

    L --> DD[Evidence Selection]
    S --> DD
    F --> DD

    DD --> G[Gemini Structured Generation]
    G --> CV[Deterministic Citation Validation]
    CV --> EV[Semantic Evidence Verification]
    EV --> R[Final Response]

    R --> API
    API --> UI

    classDef interface fill:#2563eb,color:#fff,stroke:#1d4ed8
    classDef storage fill:#475569,color:#fff,stroke:#334155
    classDef retrieval fill:#7c3aed,color:#fff,stroke:#6d28d9
    classDef validation fill:#0f766e,color:#fff,stroke:#115e59
    classDef generation fill:#b45309,color:#fff,stroke:#92400e

    class U,UI,API interface
    class CS,DB,QH storage
    class RE,L,S,F,DD retrieval
    class CV,EV,R validation
    class G generation
```

The web application currently uses expanded Lite retrieval with document-diverse evidence selection in authenticated workspaces. Standard and Full retrieval profiles are available through the CLI.

---

## Reliability Pipeline

CiteGuard uses multiple validation layers instead of trusting unrestricted LLM-generated answers.

```mermaid
flowchart TD
    Q[Natural Language Question] --> RET[Retrieve Relevant Evidence]
    RET --> GEN[Generate Structured Claims]
    GEN --> NORM[Normalize Citation Identifiers]
    NORM --> VALID{Citations Valid?}

    VALID -->|No| RETRY[One Controlled Regeneration Attempt]
    RETRY --> CHECK{Citations Valid Now?}

    CHECK -->|No| ABS[Abstain]
    CHECK -->|Yes| SEM[Semantic Evidence Verification]
    VALID -->|Yes| SEM

    SEM --> SUPPORT{Claims Supported?}
    SUPPORT -->|No| ABS
    SUPPORT -->|Yes| CONFLICT{Conflicting Evidence?}

    CONFLICT -->|Yes| FLAG[Report Conflicting Claims]
    CONFLICT -->|No| COVER{Question Coverage}

    COVER -->|Complete| ANS[Supported Answer]
    COVER -->|Partial| PART[Partial Answer]
    COVER -->|None| ABS

    classDef success fill:#15803d,color:#fff,stroke:#166534
    classDef warning fill:#b45309,color:#fff,stroke:#92400e
    classDef failure fill:#b91c1c,color:#fff,stroke:#991b1b
    classDef process fill:#2563eb,color:#fff,stroke:#1d4ed8

    class ANS success
    class PART,FLAG,RETRY warning
    class ABS failure
    class RET,GEN,NORM,SEM process
```

Ambiguous questions can return a clarification request, while external API failures are reported separately as system errors.

### Response Statuses

| Status | Meaning |
|---|---|
| `SUPPORTED` | RAG claims passed citation and semantic validation, or a supported lookup matched audited table evidence. |
| `PARTIAL` | Some requested information could not be supported. |
| `ABSTAINED` | Evidence is insufficient or validation failed. |
| `AMBIGUOUS` | The question requires additional clarification. |
| `CONFLICT` | Comparable sources contain contradictory statements. |
| `ERROR` | An external API or software failure occurred. |

### Citation Validation

The deterministic citation validator checks:

1. Whether the cited chunk identifier exists.
2. Whether the chunk belongs to the retrieved context.
3. Whether a supporting quotation is present.
4. Whether the quotation occurs in the cited passage after normalization.
5. Whether the response structure is consistent with its declared status.

Filename and page numbers are resolved programmatically from source metadata rather than generated freely by the LLM.

A separate semantic verification pass evaluates whether the cited evidence supports the generated claims.

These safeguards reduce unsupported generation but do not provide a mathematical guarantee of factual correctness.

---

## Execution Profiles

CiteGuard supports three retrieval configurations for different hardware and resource requirements.

| Capability | Lite | Standard | Full |
|---|:---:|:---:|:---:|
| BM25 retrieval | Yes | Yes | Yes |
| Dense embeddings | No | Yes | Yes |
| FAISS | No | Yes | Yes |
| Hybrid retrieval | No | Yes | Yes |
| Cross-encoder reranking | No | No | Yes |
| Gemini generation | Yes | Yes | Yes |
| Citation validation | Yes | Yes | Yes |
| Semantic verification | Yes | Yes | Yes |
| PyTorch required | No | Yes | Yes |
| Resource requirement | Low | Medium | High |

### Lite Mode

Uses a standard-library BM25 implementation without requiring neural retrieval models.

Designed for:

- Low-resource laptops.
- CPU-only execution.
- Storage-constrained environments.
- Lightweight local application deployment.

### Standard Mode

Combines dense semantic retrieval and sparse keyword retrieval using Reciprocal Rank Fusion.

### Full Mode

Adds cross-encoder reranking to the hybrid retrieval pipeline.

All profiles retain the same core citation and evidence verification mechanisms.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Programming language | Python |
| Frontend | Streamlit |
| Backend | FastAPI, Uvicorn |
| Database | SQLite |
| PDF processing | PyMuPDF, pdfplumber |
| Sparse retrieval | BM25 |
| Dense retrieval | Sentence Transformers, MiniLM |
| Vector indexing | FAISS |
| Neural computation | PyTorch |
| Ranking | Reciprocal Rank Fusion, Cross-Encoder |
| Language model | Google Gemini |
| Structured responses | Pydantic |
| Evaluation | pandas, NumPy, matplotlib |
| Testing | pytest |
| CLI | argparse, Rich |
| Development | Google Colab, VS Code |
| Containerization | Docker, Docker Compose |
| CI | GitHub Actions |

---

## Research Dataset

The initial evaluation corpus consists of eight influential computer vision research papers.

| Paper | Year | Pages | Source |
|---|---:|---:|---|
| VGG | 2014 | 14 | [arXiv:1409.1556](https://arxiv.org/abs/1409.1556) |
| GoogLeNet | 2014 | 12 | [arXiv:1409.4842](https://arxiv.org/abs/1409.4842) |
| ResNet | 2015 | 12 | [arXiv:1512.03385](https://arxiv.org/abs/1512.03385) |
| DenseNet | 2016 | 9 | [arXiv:1608.06993](https://arxiv.org/abs/1608.06993) |
| MobileNet | 2017 | 9 | [arXiv:1704.04861](https://arxiv.org/abs/1704.04861) |
| MobileNetV2 | 2018 | 14 | [arXiv:1801.04381](https://arxiv.org/abs/1801.04381) |
| EfficientNet | 2019 | 11 | [arXiv:1905.11946](https://arxiv.org/abs/1905.11946) |
| Vision Transformer | 2020 | 22 | [arXiv:2010.11929](https://arxiv.org/abs/2010.11929) |
| **Total** | | **103** | |

### Corpus Statistics

| Attribute | Count |
|---|---:|
| Documents | 8 |
| PDF pages | 103 |
| Extracted words | 64,299 |
| Detected table candidates | 80 |
| Evidence chunks | 473 |
| Table chunks | 47 |

Table detection, section identification, and layout reconstruction are heuristic.

The original research papers remain the intellectual property of their respective authors and rights holders.

---

## Installation
### Document Registry Initialization

The document registry initializes automatically when
the FastAPI backend starts.

Existing processed corpora can be registered automatically. In authenticated V3, new accounts start with empty private libraries; upload PDFs through the UI. The original shared development corpus is not automatically exposed to new accounts.

Registry and corpus integrity diagnostics are available at:

http://127.0.0.1:8000/registry/status

### Prerequisites

- Python 3.11 recommended.
- Git.
- Gemini API key.
- Internet connectivity for LLM requests.

A dedicated GPU is not required for Lite mode.

### 1. Clone the repository

```bash
git clone -b development/v3 https://github.com/codewithtrisha09/CiteGuard.git
cd CiteGuard
```

### 2. Create a dedicated environment

Using Conda:

```bash
conda create -n citeguard python=3.11 pip -y
conda activate citeguard
```

Alternatively, using Python's virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

For the lightweight web application:

```bash
python -m pip install -r requirements-lite.txt
```

For neural retrieval and Full mode:

```bash
python -m pip install -r requirements.txt
```

The full dependency versions were originally recorded in Google Colab. Platform-specific adjustments may be necessary.

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a template.

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.1-flash-lite
GEMINI_FALLBACK_MODEL=gemini-2.5-flash
```

Model availability depends on the Gemini API account and current service availability.

Never commit API keys or `.env` files.


---

## Running the Application

### Web Application

Open two terminals in the project directory using the same Python environment.

#### Terminal 1 — FastAPI Backend

```bash
python -m uvicorn api.app:app --host 127.0.0.1 --port 8000
```

#### Terminal 2 — Streamlit Frontend

```bash
python -m streamlit run frontend/app.py --server.address 127.0.0.1
```

Open:

| Service | URL |
|---|---|
| Research workspace | http://127.0.0.1:8501 |
| FastAPI documentation | http://127.0.0.1:8000/docs |
| Backend health | http://127.0.0.1:8000/health |

Keep both terminals running while using the application. Register a new account (username 3–40 characters, password 12–128 characters), log in and upload PDFs to your private workspace. The CLI continues to use the development corpus and is not an authenticated multi-user interface.

### Docker Compose Deployment

With Docker Engine and Compose installed, configure `.env` as described above and run:

```bash
docker compose up -d --build --wait
docker compose ps
```

The frontend is available at http://127.0.0.1:8501 and the backend at http://127.0.0.1:8000. Stop any existing local servers using these ports first.

```bash
docker compose logs -f
docker compose down
```

Named volumes preserve PDFs, processed chunks and SQLite storage, including private workspaces under the storage volume. Do not use `docker compose down -v` unless you intend to delete these volumes. Existing volumes do not automatically receive updated seed evidence from rebuilt images.

A Gemini key is required for ordinary RAG, but the validated offline numerical smoke test requires no external LLM calls. Docker is not required for the existing Conda workflow.

### Command-Line Interface

Lightweight interactive mode:

```bash
python main.py --profile lite --interactive
```

Single question:

```bash
python main.py --profile lite --query "How many parameters does EfficientNet-B0 have?"
```

Standard retrieval:

```bash
python main.py --profile standard --interactive
```

Full retrieval:

```bash
python main.py --profile full --interactive
```

Detailed diagnostics:

```bash
python main.py --profile lite --query "Compare ResNet and DenseNet" --debug
```

Machine-readable output:

```bash
python main.py --profile lite --query "What is compound scaling?" --json
```

### Document Processing

Inspect the PDF corpus:

```bash
python inspect_pdfs.py
```

Parse and chunk documents:

```bash
python ingest.py
```

Build the neural retrieval index:

```bash
python build_index.py
```

Lite mode does not require a FAISS index.

After document uploads or deletions, Standard and Full profiles require rebuilding their index before use.

---

## Example Queries

### Numerical Question

**Question:**

> How many parameters does EfficientNet-B0 have?

**Answer:**

EfficientNet-B0 has **5.3 million parameters**.

`[EfficientNet_2019.pdf, p. 6]`

**Supporting evidence:**

```text
EfficientNet-B0 77.1% 93.3% 5.3M 1x 0.39B 1x
```

### Architectural Question

**Question:**

> How does ResNet address the degradation problem?

**Answer:**

ResNet introduces residual learning, allowing stacked layers to learn a residual mapping rather than directly learning the desired underlying mapping.

Shortcut connections enable the original mapping to be represented as:

$$H(x)=F(x)+x$$

`[ResNet_2015.pdf, p. 2]`

### Cross-Document Comparison

**Question:**

> Compare the connectivity of ResNet and DenseNet.

ResNet combines features through additive shortcut connections, whereas DenseNet concatenates feature maps from preceding layers.

This question tests multi-document retrieval, evidence coverage, and comparative reasoning.

### Unanswerable Question

**Question:**

> What accuracy did VGG achieve on my private medical dataset that is not included in the documents?

**Status:** `ABSTAINED`

The provided documents do not contain sufficient evidence to answer this question.

### Ambiguous Question

**Question:**

> Which architecture is the best?

**Status:** `AMBIGUOUS`

The system requests clarification regarding the task, dataset, or evaluation metric.

### Conflicting Evidence

In a controlled synthetic experiment, two sources reported different accuracy values under identical experimental conditions.

CiteGuard returned `CONFLICT`, preserved both reported values, and avoided selecting an unsupported definitive result.

---

## API Reference

The FastAPI backend exposes the following REST endpoints. Workspace endpoints require an `Authorization: Bearer <token>` header. Health and registration/login are public; logout and identity require authentication.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Backend health and version |
| POST | `/auth/register` | Create account (201 on success) |
| POST | `/auth/login` | Obtain bearer session token |
| GET | `/auth/me` | Current authenticated identity |
| POST | `/auth/logout` | Revoke current session |
| GET | `/documents` | List registered documents |
| POST | `/documents/upload` | Upload and process a PDF |
| DELETE | `/documents/{id}` | Remove a document |
| GET | `/documents/{id}/pdf` | Retrieve original PDF |
| GET | `/documents/{id}/pages/{page}` | Render original PDF page |
| POST | `/ask` | Evidence-grounded question answering |
| GET | `/stats` | Corpus statistics |
| GET | `/history` | Persistent query history |
| DELETE | `/history` | Clear query history |

### Authentication example

Register and log in through the Streamlit UI or Swagger at `/docs`. Login accepts JSON with `username` and `password`, and returns `access_token`, `token_type` and `expires_in` (28,800 seconds). Use the returned token in the Authorization header for subsequent workspace requests. Never publish tokens or passwords.

### Example API Request

```json
{
  "question": "How many parameters does EfficientNet-B0 have?",
  "debug": false
}
```

Send this request to:

```text
POST /ask
```

### Example Response

```json
{
  "status": "SUPPORTED",
  "answer": "EfficientNet-B0 has 5.3M parameters. [EfficientNet_2019.pdf, p. 6]",
  "citations": [
    {
      "filename": "EfficientNet_2019.pdf",
      "page_number": 6,
      "section_title": "5.1. Scaling Up MobileNets and ResNets",
      "quote": "EfficientNet-B0 77.1% 93.3% 5.3M 1x 0.39B 1x"
    }
  ]
}
```

The actual response also includes additional metadata, validation information, and latency measurements.

---

## Experimental Evaluation

### Benchmark Design

The V1 benchmark consists of 40 questions spanning eight evaluation categories.

| Category | Questions |
|---|---:|
| Direct factual | 8 |
| Numerical | 6 |
| Table-based | 6 |
| Cross-document | 5 |
| Multi-part | 4 |
| Unanswerable | 5 |
| Ambiguous | 3 |
| Adversarial and false premise | 3 |
| **Total** | **40** |

The evaluation prioritizes citation location accuracy, evidence grounding, explicit abstention, edge-case handling, and failure analysis.

### Retrieval Benchmark

Twenty-nine answerable questions were evaluated across four retrieval configurations, resulting in 116 retrieval experiments.

| Retrieval Configuration | Source Recall@5 | Complete Source Coverage |
|---|---:|---:|
| BM25 | 91.38% | 86.21% |
| Dense | **96.55%** | **93.10%** |
| Hybrid | 94.83% | 89.66% |
| Hybrid + Reranking | 93.10% | 86.21% |

![Retrieval Performance Comparison](evaluation/results/retrieval_comparison.png)

Dense retrieval achieved the highest source-level recall in this experiment.

The results demonstrate that increasing retrieval complexity does not necessarily improve document-level coverage.

Source-level recall measures retrieval of the expected research papers, not exact gold-passage retrieval.

### End-to-End Baseline Evaluation

| Metric | Result |
|---|---:|
| Completed questions | 40 |
| Correct response statuses | 33 |
| Status accuracy | **82.50%** |
| Abstention recall | **100%** |
| Abstention precision | 66.67% |
| False abstentions | 4 |
| False abstention rate on answerable questions | 13.79% |
| Citation ID validity | **100%** |
| Original-page quotation match | **58/58** |
| Average latency | 12.83 seconds |

### Category-Wise Status Accuracy

> Historical breakdown retained for review: the category counts below sum to 31 correct, not the reported baseline total of 33. Reconcile against saved evaluation artifacts before citing these category metrics.

| Category | Correct | Total | Accuracy |
|---|---:|---:|---:|
| Factual | 6 | 8 | 75.00% |
| Numerical | 4 | 6 | 66.67% |
| Table-based | 6 | 6 | 100% |
| Cross-document | 2 | 5 | 40.00% |
| Multi-part | 4 | 4 | 100% |
| Unanswerable | 5 | 5 | 100% |
| Ambiguous | 3 | 3 | 100% |
| Adversarial and false premise | 3 | 3 | 100% |

### Baseline Response Distribution

```mermaid
pie showData
    title Response Distribution - 40 Questions
    "SUPPORTED" : 22
    "ABSTAINED" : 12
    "PARTIAL" : 3
    "AMBIGUOUS" : 3
```

### Citation Audit

All 58 emitted baseline quotations were checked against their original cited PDF pages.

| Audit Metric | Result |
|---|---:|
| Total quotations | 58 |
| Matched quotations | 58 |
| Original-page quotation match rate | **100%** |

The audit independently checks quotation presence and source location using normalized PDF page text.

Quotation presence alone does not establish complete semantic claim support.

### Representative Semantic Audit

Five selected answers were reviewed against their expected answers and cited quotations.

| Metric | Result |
|---|---:|
| Factual correctness | 5/5 |
| Evidence support | 5/5 |
| Complete required source coverage | 4/5 |

One answer correctly compared ResNet and DenseNet but cited only the DenseNet paper.

This demonstrates the distinction between factual correctness, citation support, and complete source coverage.

These findings describe a small selected sample and must not be generalized to all benchmark questions.

### Controlled Conflict Evaluation

Two synthetic sources reported contradictory top-1 accuracy values of 85% and 91% under identical experimental conditions.

The system:

- Returned `CONFLICT`.
- Preserved both reported values.
- Validated both quotations.
- Verified both individual claims.
- Avoided choosing an unsupported definitive result.

This V1 experiment tested generation and verification using synthetic evidence rather than full end-to-end conflict retrieval from actual PDFs. V3 extends this evaluation to eight synthetic PDF fixtures (see milestone 7).

### V2 Lightweight Smoke Test

| Query Type | Status | Latency |
|---|---|---:|
| Numerical | SUPPORTED | 5.609s |
| Architectural | SUPPORTED | 6.440s |
| Unanswerable | ABSTAINED | 1.810s |
| Ambiguous | AMBIGUOUS | 0.917s |

- Expected status matches: 4/4.
- Average latency: 3.694 seconds.
- Total API calls: 6.

This small smoke test demonstrates lightweight execution but is not a controlled latency comparison against the full V1 benchmark.

---

## Failure Analysis

CiteGuard intentionally prioritizes reliability over unrestricted answer generation.

The evaluation identified several failure modes.

### 1. Citation Identifier Formatting

The LLM occasionally omitted the required `chunk_` identifier prefix.

A deterministic normalization function was introduced to repair identifiers only when the corrected identifier exactly matches an existing retrieved chunk.

Unknown identifiers and fabricated quotations remain rejected.

### 2. Quotation Mismatch

Some generated quotations did not occur in their cited passages.

A controlled regeneration mechanism was introduced to provide one additional opportunity to produce valid supporting evidence.

Seven failed baseline questions were retested.

| Outcome | Count |
|---|---:|
| Recovered to SUPPORTED | 3 |
| Improved to PARTIAL | 1 |
| Unchanged | 1 |
| Regressed | 2 |

Only one recovery was directly associated with the regeneration attempt.

Other recoveries demonstrate model response variability.

### 3. Cross-Document Retrieval

The baseline cross-document status accuracy was 40%.

Retrieval sometimes overrepresented one research paper while excluding relevant evidence from another.

V2 introduces document-aware retrieval and balanced evidence selection to address this limitation.

A full post-upgrade evaluation remains pending.

### 4. Scientific PDF Extraction

Observed extraction artifacts include:

- Unicode ligatures.
- Incorrect reading order.
- Broken mathematical expressions.
- Incorrect section classification.
- Ambiguous table serialization.

### 5. External LLM Availability

Temporary Gemini service errors interrupted evaluation and application requests.

The project includes checkpoint-based benchmark recovery and explicit error reporting.

API timeout handling and model fallback are resilience improvements, but external service availability can still affect application latency.

### Detailed Report

See [Failure Analysis](evaluation/FAILURE_ANALYSIS.md) for additional experimental findings and corrective actions.

---

## Testing

The development test suites cover ingestion, retrieval, citation normalization, lightweight execution, and execution profile integration.

| Test Suite | Tests Passed |
|---|---:|
| Document ingestion | 10 |
| Neural and hybrid retrieval | 16 |
| Citation normalization | 6 |
| Lightweight retrieval | 10 |
| Execution profile integration | 6 |
| **Total** | **48** |

### V3 regression tests

```bash
python -m pytest tests/test_pdf_highlighter.py tests/test_answer_cache.py tests/test_registry_initializer.py tests/test_corpus_integrity.py tests/test_conversation_manager.py tests/test_query_rewriter.py -v
```

Confirmed separately: 17 cache tests, 14 registry and
integrity tests, and 28 conversation regression tests.
All 59 tests passed across these V3 development suites.
The highlighting suite total remains to be confirmed.

### Scientific table regression tests

| Suite | Passed |
|---|---:|
| Numerical normalization | 25 |
| Geometry reconstruction | 10 |
| Native table detection | 10 |
| Structural quality validation | 12 |
| Table retrieval | 16 |
| **Total** | **73** |

```bash
python -m pytest tests/test_table_retriever.py tests/test_table_quality.py tests/test_native_table_detector.py tests/test_table_geometry.py tests/test_numeric_normalizer.py -v
```

The 73 tests passed in 11.56 seconds in the recorded run. This is a development regression result, not exhaustive API integration coverage.

### Numerical reasoning regression tests

```bash
python -m pytest tests/test_numerical_query_parser.py tests/test_numerical_safety.py -v
```

The parser suite passed 20/20 in 0.97 seconds and the safety suite passed 16/16 in 1.19 seconds. A combined parser and table regression run passed 93/93 in 9.71 seconds. Together with the separately executed safety suite, 109 distinct tests passed; this is not a single full-repository test run.

### Final V3 selected regression suite

```bash
python -m pytest tests/test_auth_store.py tests/test_user_isolation.py tests/test_numerical_query_parser.py tests/test_numerical_safety.py tests/test_table_retriever.py tests/test_table_quality.py tests/test_native_table_detector.py tests/test_table_geometry.py tests/test_numeric_normalizer.py tests/test_scientific_query_expander.py tests/test_lite_retriever.py tests/test_monitoring.py -q
```

Recorded result: **147 passed in 12.54s**. This includes the final retrieval and monitoring integration; it is not the entire repository test suite or a code coverage measurement.

### Run the Complete Test Suite

Requires full retrieval dependencies:

```bash
python -m pytest tests/ -v
```

### Run Lightweight Tests

```bash
python -m pytest tests/test_ingestion.py tests/test_citation_normalization.py tests/test_lite_retriever.py tests/test_execution_profiles.py -v
```

### Test Coverage

- Document and chunk integrity.
- Source metadata preservation.
- Persistent index integrity.
- Dense and sparse retrieval.
- Hybrid retrieval and reranking.
- Empty and invalid queries.
- Citation identifier normalization.
- Rejection of fabricated identifiers.
- Rejection of invalid quotations.
- Unicode normalization.
- Lightweight retrieval initialization.
- Execution profile compatibility.

The 48 passing tests were recorded across development test suites. They do not constitute a measured code coverage percentage or exhaustive production integration testing.

---

## Project Structure

```text
CiteGuard/
|
|-- api/
|   `-- app.py
|
|-- frontend/
|   `-- app.py
|
|-- data/
|   |-- pdfs/
|   `-- processed/
|       |-- chunks.json
|       |-- parsed_documents.json
|       |-- ingestion_summary.json
|       `-- inspection_report.json
|
|-- indexes/
|   |-- faiss.index
|   |-- metadata.json
|   `-- manifest.json
|
|-- src/
|   |-- pdf_parser.py
|   |-- chunker.py
|   |-- embeddings.py
|   |-- retriever.py
|   |-- lite_retriever.py
|   |-- retriever_factory.py
|   |-- diverse_retriever.py
|   |-- document_diversity.py
|   |-- document_registry.py
|   |-- document_service.py
|   |-- query_history.py
|   |-- query_analyzer.py
|   |-- generator.py
|   |-- schemas.py
|   |-- llm_client.py
|   |-- citation_validator.py
|   |-- evidence_validator.py
|   |-- pdf_highlighter.py
|   |-- answer_cache.py
|   |-- registry_initializer.py
|   |-- corpus_integrity.py
|   |-- conversation_manager.py
|   |-- query_rewriter.py
|   |-- numeric_normalizer.py
|   |-- table_reconstructor.py
|   |-- table_geometry.py
|   |-- column_detector.py
|   |-- header_detector.py
|   |-- automatic_table_reconstructor.py
|   |-- native_table_detector.py
|   |-- table_quality.py
|   |-- hybrid_table_extractor.py
|   |-- table_evidence_store.py
|   |-- table_retriever.py
|   |-- structured_table_chunks.py
|   |-- structured_answer.py
|   |-- numerical_reasoner.py
|   |-- numerical_query_parser.py
|   |-- numerical_answer.py
|   |-- auth.py
|   |-- scientific_query_expander.py
|   |-- expanded_lite_retriever.py
|   |-- monitoring.py
|   `-- pipeline.py
|
|-- tests/
|   |-- test_ingestion.py
|   |-- test_retrieval.py
|   |-- test_citation_normalization.py
|   |-- test_lite_retriever.py
|   |-- test_execution_profiles.py
|   |-- test_pdf_highlighter.py
|   |-- test_answer_cache.py
|   |-- test_registry_initializer.py
|   |-- test_corpus_integrity.py
|   |-- test_conversation_manager.py
|   |-- test_query_rewriter.py
|   |-- test_numeric_normalizer.py
|   |-- test_table_geometry.py
|   |-- test_native_table_detector.py
|   |-- test_table_quality.py
|   |-- test_table_retriever.py
|   |-- test_numerical_query_parser.py
|   |-- test_numerical_safety.py
|   |-- test_auth_store.py
|   |-- test_user_isolation.py
|   |-- test_scientific_query_expander.py
|   `-- test_monitoring.py
|
|-- evaluation/
|   |-- build_dataset.py
|   |-- test_dataset.json
|   |-- retrieval_benchmark.py
|   |-- qa_benchmark.py
|   |-- FAILURE_ANALYSIS.md
|   |-- results/
|   |-- v2_results/
|   |-- table_benchmark.py
|   |-- hybrid_table_benchmark.py
|   |-- table_gold_benchmark.py
|   |-- table_region_experiment.py
|   |-- table_visual_audit.py
|   |-- numerical_benchmark.py
|   |-- build_conflict_corpus.py
|   |-- ingest_conflict_corpus.py
|   |-- conflict_benchmark.py
|   |-- query_expansion_benchmark.py
|   |-- comparative_benchmark.py # Local, incomplete benchmark
|   |-- conflict_corpus/       # Synthetic PDF fixtures
|   |-- conflict_processed/    # Generated locally
|   `-- v3_results/
|
|-- storage/
|   |-- table_evidence.json   # Approved public evidence
|   |-- auth.db               # Local, ignored
|   `-- workspaces/           # Private, ignored
|-- build_table_evidence.py
|-- approve_table_evidence.py
|-- verify_table_evidence.py
|-- verify_table_context.py
|-- config.py
|-- inspect_pdfs.py
|-- ingest.py
|-- build_index.py
|-- search.py
|-- main.py
|-- requirements.txt
|-- requirements-lite.txt
|-- Dockerfile.backend
|-- Dockerfile.frontend
|-- docker-compose.yml
|-- .dockerignore
|-- .github/workflows/docker-ci.yml
|-- .env.example
|-- .gitignore
`-- README.md
```

---

## V3 — Advanced Research Intelligence Platform

> V3 release candidate on `development/v3`. The running API reports `3.0.0-dev`. The final release tag and merge are not yet confirmed. V2 remains available at tag `v2.0.0`.

V3 focuses on interactive evidence verification, computational
efficiency, conversational intelligence, scientific reasoning,
and production-oriented engineering.

### 1. Interactive PDF Evidence Highlighting

CiteGuard now automatically locates supporting quotations
on the original PDF page and highlights the corresponding
text regions.

#### Implementation

- Native PyMuPDF text search.
- Unicode normalization for scientific ligatures.
- Consecutive word matching.
- Geometric evidence localization.
- In-memory PDF annotation.
- Downloadable highlighted evidence images.
- Persistent evidence visualization across Streamlit reruns.
- Explicit warnings when visual matching fails.

The original PDF files remain unchanged.

```mermaid
flowchart LR
    A[Cited Quotation] --> B[Native PDF Search]
    B --> C{Match Found?}
    C -->|Yes| F[Highlight Evidence]
    C -->|No| D[Normalized Word Matching]
    D --> E{Match Found?}
    E -->|Yes| F
    E -->|No| G[Display Unmodified Page]
    F --> H[Render Evidence Image]
    G --> H
    H --> I[Streamlit Evidence Viewer]
```

#### Validation Results

| Metric | Result |
|---|---|
| Scientific table evidence localization | Passed |
| EfficientNet-B0 source page | Page 6 |
| Matching method | NORMALIZED |
| Highlighted regions | 7 |
| Frontend-backend integration | Verified |
| Original PDF modification | None |

The highlighting engine deliberately avoids approximate
fuzzy matches to reduce misleading evidence visualization.

### 2. Corpus-Aware Answer Caching

CiteGuard now stores previously verified answers in a
persistent SQLite cache to reduce redundant LLM requests,
response latency, and API token consumption.


#### Cache Architecture

```mermaid
flowchart TD
    Q[User Question] --> K[Generate Cache Key]

    C[Corpus SHA-256 Fingerprint] --> K
    M[Model Configuration] --> K
    P[Pipeline Fingerprint] --> K

    K --> L{Cache Lookup}

    L -->|HIT| A[Return Previously Verified Answer]
    L -->|MISS| R[Execute RAG Pipeline]

    R --> V[Citation and Semantic Verification]
    V --> S{Supported Answer?}

    S -->|Yes| DB[(SQLite Answer Cache)]
    S -->|No| N[Return Without Caching]

    DB --> O[Display Cited Response]
    A --> O
    N --> O
```

#### Cache Safety Mechanisms

- SHA-256 corpus fingerprinting.
- Model-aware cache keys.
- Pipeline configuration fingerprinting.
- Automatic cache-key changes after corpus updates.
- 24-hour cache expiration.
- Persistent SQLite storage.
- Cache statistics and manual clearing.
- Preservation of original supporting citations.

Only SUPPORTED responses containing citations and no
reported validation errors are eligible for caching.

Errors, partial answers, abstentions, ambiguous responses,
and conflicting responses are not cached.

#### Measured Results

| Metric | Result |
|---|---|
| Cache regression tests | 17/17 passed |
| Original response latency | 7.583 seconds |
| Live cache HIT | Verified |
| New Gemini API calls on cache HIT | 0 |
| Original citations preserved | Yes |
| Cache lifetime | 24 hours |

Cached response latency and end-to-end corpus-change
invalidation will be evaluated in the final V3 benchmark.

### 3. Automated Document Registry Initialization

CiteGuard automatically initializes its SQLite document
registry when the FastAPI backend starts, eliminating
manual registration of the existing research corpus.

#### Implementation

- Automatic PDF discovery at startup.
- Idempotent document registration.
- SHA-256 document fingerprinting.
- PDF page-count validation.
- Detection of missing and modified documents.
- Indexed versus unprocessed document classification.
- Corpus integrity checks before retrieval and cache lookup.
- Explicit error responses when indexed evidence is unavailable.

#### Initialization Workflow

```mermaid
flowchart TD
    A[Backend Startup] --> B[Discover PDF Documents]
    B --> C[Validate PDFs and Compute SHA-256]
    C --> D[Initialize SQLite Registry]
    D --> E[Check Processed Evidence]
    E --> F{Document State}
    F -->|Indexed| G[READY]
    F -->|Unprocessed| H[REGISTERED]
    F -->|Missing or Modified| I[FAILED]

    Q[User Question] --> J[Corpus Integrity Check]
    J --> K{Corpus Valid?}
    K -->|Yes| L[Cache Lookup and RAG Pipeline]
    K -->|No| M[Block Answer and Report Error]
```

#### Validation Results

| Metric | Result |
|---|---|
| Registry initialization tests | 8/8 passed |
| Corpus integrity tests | 6/6 passed |
| Total regression tests | 14/14 passed |
| Registered research documents | 8 |
| Ready documents | 8 |
| Corpus integrity | Valid |
| Initialization errors | 0 |

#### Diagnostic API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/registry/status` | Startup registration report and corpus integrity status |

#### Limitations

Corpus integrity checking currently hashes indexed PDFs
before answering questions, introducing additional disk I/O.

Fresh registry initialization trusts the filename association
between existing PDFs and processed chunks. Stronger
ingestion-time provenance tracking remains future work.

Unprocessed PDFs still require ingestion before retrieval.

Live API rejection of modified or missing documents remains
to be validated through integration testing.

### 4. Context-Aware Conversational Retrieval

The web application supports bounded, browser-session conversation memory and deterministic query rewriting. Previous generated answers are not used as scientific evidence.

- Up to five eligible turns retained.
- Model variant substitution and pronoun resolution.
- Missing-context and ambiguous-reference clarification.
- Context-aware cache keys and visible standalone queries.
- Conversation reset and memory clearing after corpus changes.
- No additional LLM calls for deterministic rewriting.

```mermaid
flowchart TD
    Q[User Question] --> R[Query Rewriter]
    M[Session Memory] --> R
    R --> A{Clarification Needed?}
    A -->|Yes| C[Request Clarification]
    A -->|No| S[Resolved Question]
    S --> K{Context-Aware Cache}
    K -->|Hit| O[Previously Verified Answer]
    K -->|Miss| E[PDF Retrieval and Verification]
    E --> O
    O --> U[Display Response]
    O --> T{Eligible Turn?}
    T -->|Yes| M
```

#### Live validation

| Question | Resolved question | Status | Latency |
|---|---|---|---:|
| How many parameters does EfficientNet-B0 have? | Unchanged | SUPPORTED | 7.260s |
| What about B7? | How many parameters does EfficientNet-B7 have? | SUPPORTED | 6.472s |
| What is its accuracy? | What is EfficientNet-B7's accuracy? | SUPPORTED | 23.481s |
| What about B0? | What is EfficientNet-B0's accuracy? | ABSTAINED | 12.036s |

| Metric | Result |
|---|---|
| Original conversation regression suite | 25/25 passed |
| Expanded regression suite | 28/28 passed |
| Conversation manager tests | 14/14 passed |
| Query rewriter tests | 14/14 passed |
| Regression execution time | 0.33 seconds |
| Correct follow-up resolutions | 3/3 |
| Supported answers | 3/4 |
| Mean response latency | 12.31s |
| Missing-context clarification after reset | Verified in live UI |
| Additional LLM rewriting calls | 0 |

The final turn failed citation validation despite correct query resolution. After clearing the conversation, asking "What about B7?" correctly returned a clarification request. These are functional smoke tests, not a comprehensive conversational benchmark.

#### Limitations

Rule-based resolution covers recognized architectures and common follow-up patterns only. Complex comparisons and general reference resolution remain incomplete. Context-aware cache keys may reduce reuse. The current UI may display a cache miss label even for clarification responses that do not require generation.

### 5. Scientific Table Reconstruction and Verified Local Retrieval

V3 combines native PyMuPDF table detection with word geometry, automatic column and header detection, numerical normalization, structural quality checks and conservative extraction fallbacks.

Verified local lookup is implemented for EfficientNet B0–B7, using four metrics from ImageNet Table 2 (PDF page 6): top-1 accuracy, top-5 accuracy, parameters and FLOPS. The 32 approved cells retain model identity, source coordinates, dataset context and SHA-256 document fingerprints.

```mermaid
flowchart TD
    A[Scientific PDF] --> B[Native Region Detection]
    B --> C[Geometry Reconstruction]
    C --> D{Structural Quality Gate}
    D -->|Pass| E[Reference and PDF Audit]
    D -->|Fail| F[Preserve Original or Native Evidence]
    E --> G[Verified Evidence Store]
    Q[Resolved User Question] --> H[Corpus Integrity Check]
    H --> I{Supported Verified Lookup?}
    G --> I
    I -->|Yes| J[Local Answer with PDF Citations]
    I -->|No| K[Answer Cache and RAG]
    F --> K
```

#### Experimental results

| Metric | Result |
|---|---:|
| Original table candidates evaluated | 41 |
| Native regions matched | 16 |
| Geometry reconstruction completion | 8/41 (19.51%) |
| Structurally accepted candidates | 1/41 (2.44%) |
| Native fallback candidates | 15 |
| Original fallback candidates | 25 |
| Recovered EfficientNet table | 24 rows × 7 columns |
| Reference agreement | 32/32 |
| PDF coordinate audit | 32/32 |
| Audited and approved numerical cells | 32 |
| Approved cell bounding-box coverage | 100% |
| Model-level structured chunks generated | 8 |
| Table regression tests | 73/73 |
| Offline retrieval smoke tests | 7/7 |
| Geometry baseline runtime | 1.0093s |
| Hybrid benchmark runtime | 40.5035s |

The hybrid approach recovered missing model identities and metric columns in the EfficientNet performance table, but did not improve overall geometry completion. Structural acceptance and cell counts are not corpus-wide extraction accuracy.

#### Live lookup performance

| Query | Execution path | Observed latency |
|---|---|---:|
| EfficientNet-B3 accuracy (original run) | RAG | 10.130s |
| EfficientNet-B3 accuracy (verified lookup) | Local | 0.249s |
| EfficientNet-B4 FLOPS | Local | 0.429s |
| B0 versus B7 parameter comparison | RAG fallback | 11.635s |

The B3 lookup showed an observed 40.68× speedup and 97.54% latency reduction, with zero external LLM calls. These are individual executions, not a controlled aggregate benchmark. The comparison punctuation fix remains to be confirmed.

#### Reproducibility

```bash
python evaluation/table_benchmark.py
python evaluation/hybrid_table_benchmark.py
python evaluation/table_gold_benchmark.py
python build_table_evidence.py
python verify_table_evidence.py
python verify_table_context.py
```

The approval script (`approve_table_evidence.py`) is specific to the audited EfficientNet PDF and reference values. Review the source and context before running it. Rebuilding the evidence store resets approval; do not approve arbitrary PDFs automatically.

The approved public research evidence is stored in `storage/table_evidence.json`. Local SQLite databases and query history must not be committed.

#### Limitations

- Only the audited EfficientNet table cells are approved for local lookup.
- Unsupported question formats and contexts use ordinary RAG.
- The local lookup path is integrated into the web API; CLI parity is not established.
- Structured citations display the original PDF page; exact coordinate-based highlighting is pending.
- Supported arithmetic and ranking are implemented in milestone 6; general cross-table reasoning remains future work.
- Local lookup avoids external generation, but ordinary RAG still depends on Gemini.

### 6. Deterministic Numerical Reasoning

The web API now supports local arithmetic and constrained model selection using the 32 audited EfficientNet B0–B7 numerical cells from ImageNet Table 2. Supported questions bypass Gemini and the ordinary answer cache.

#### Architecture

```mermaid
flowchart TD
    A[User Question] --> B[Corpus Integrity Check]
    B --> C[Conversational Query Resolution]
    C --> D{Supported Numerical Template?}
    D -->|Yes| E[Verified Evidence Store]
    E --> F[Source and Operand Validation]
    F --> G[Decimal Arithmetic or Ranking]
    G --> H[Calculation Trace and PDF Citations]
    D -->|No| I[Verified Table Lookup or Existing RAG]
```

#### Capabilities and safeguards

- Decimal subtraction, ratios and relative percentage changes.
- Explicit distinction between percentage points and relative percentages.
- Constrained ranking with strict and inclusive parameter budgets.
- Complete eight-model evidence required for ranking.
- Source fingerprint checks and rejection of missing, duplicate or unapproved evidence.
- Pairwise metric, unit, dataset and source compatibility checks.
- Rejection of invalid numerical values and zero denominators.
- Operand-level PDF citations and evaluated-model tables.
- Abstention when no model satisfies a supported constraint.
- Strict query templates; unsupported contexts do not trigger local calculations.

#### Example results

| Operation | Result |
|---|---:|
| B7 minus B0 parameters | 60.7M |
| B7 / B0 parameter ratio | Approximately 12.45× |
| B0 to B7 top-1 accuracy improvement | 7.2 percentage points |
| Relative top-1 accuracy improvement | Approximately 9.34% |
| B7 minus B0 FLOPS | 36.61B |
| Highest top-1 accuracy under 20M parameters | B4 — 82.9% |
| Lowest FLOPS | B0 — 390M |
| Highest accuracy under 1M parameters | ABSTAINED — no eligible model |

#### Numerical benchmark

| Metric | Measured result |
|---|---:|
| Expected outcome agreement | 12/12 (100%) |
| Incorrect outcomes | 0 |
| Mean engine latency | 6.224 ms |
| Median engine latency | 6.693 ms |
| Minimum engine latency | 0.101 ms |
| Maximum engine latency | 12.838 ms |
| External LLM calls | 0 |
| Numerical parser tests | 20/20 |
| Numerical safety tests | 16/16 |
| Previous table regression tests | 73/73 |
| Combined recorded regression results | 109/109 |
| Distinct live acceptance queries | 8/8 |

The benchmark includes five arithmetic queries, five ranking queries, one unsatisfiable constraint and one unsupported private-dataset query. The unsupported case measures parser rejection, not end-to-end RAG abstention. Engine latency excludes HTTP and Streamlit overhead and includes the fast unsupported-query rejection.

Recorded web API latencies for seven distinct queries and one repeated ranking query ranged from 0.125 to 0.264 seconds (mean 0.184 seconds). The lowest-FLOPS live query also returned the expected result, but its latency was not recorded in the supplied output.

#### Reproduce the benchmark

```bash
python evaluation/numerical_benchmark.py
```

Artifacts:

- [Numerical benchmark CSV](evaluation/v3_results/numerical_benchmark.csv)
- [Numerical benchmark summary](evaluation/v3_results/numerical_benchmark_summary.json)

#### Limitations

This is a development benchmark of supported templates, not independent evidence of general-purpose numerical reasoning accuracy. Calculations are restricted to the approved EfficientNet table; cross-table reasoning, unrestricted natural language, exhaustive ranking compatibility checks and exact cell highlighting remain incomplete. Results inherit the precision of the published source values. Ordinary RAG still depends on Gemini.

### 7. End-to-End Conflicting PDF Evaluation

V3 extends the earlier synthetic-evidence experiment to actual PDF ingestion, chunking, document-diverse Lite retrieval, Gemini generation, citation validation and semantic verification. Eight explicitly labelled synthetic PDFs are processed in an isolated evaluation corpus, without using the production answer cache or approved numerical evidence store.

```mermaid
flowchart TD
    A[Eight Synthetic PDFs] --> B[PDF Parsing and Chunking]
    B --> C[Document-Diverse Lite Retrieval]
    C --> D[RAG Generation and Verification]
    D --> E[Response Status and Cited Claims]
    E --> F[Original PDF Quotation Audit]
    F --> G[Checkpointed Benchmark Results]
```

#### Recorded results

| Case | Expected status | Actual status | Outcome | Latency |
|---|---|---|---|---:|
| C01: Identical conditions, 85% vs 91% | CONFLICT | CONFLICT | PASS | 6.263s |
| C02: Different datasets, 82% vs 94% | SUPPORTED | SUPPORTED | PASS | 4.433s |
| C03: Different metrics, 79% top-1 vs 96% top-5 | SUPPORTED | SUPPORTED | PASS | 21.730s |
| C04: Agreement on 12M parameters | SUPPORTED | SUPPORTED | PASS | 4.576s |
| C05: Missing parameter evidence | ABSTAINED | ABSTAINED | PASS | 1.016s |
| C06: Unspecified dataset | AMBIGUOUS or SUPPORTED | PARTIAL | FAIL | 5.723s |

| Metric | Result |
|---|---:|
| Strict benchmark passes | 5/6 (83.33%) |
| Expected status agreement | 5/6 (83.33%) |
| Genuine conflicts detected | 1/1 |
| False conflicts | 0 |
| Original PDF quotation audit | 10/10 (100%) |
| Required source coverage | 5/5 applicable cases |
| Expected values preserved | 5/5 applicable cases |
| Mean latency | 7.290082s |
| Terminal service errors | 0 |

C06 preserved both dataset-specific values and citations and explicitly identified the missing dataset and metric context. Its PARTIAL status did not match the predefined acceptance criteria. The original failure is retained rather than changing the scoring after evaluation.

C03 encountered a Gemini 504 timeout during query planning but completed successfully. Its latency includes that interruption.

#### Reproducibility

```bash
python evaluation/build_conflict_corpus.py
python evaluation/ingest_conflict_corpus.py
python evaluation/conflict_benchmark.py
```

The benchmark requires Gemini access and saves completed cases after each question. Rerunning resumes completed cases and retries terminal service errors. Archive the existing details file before starting a fresh run.

- [Detailed conflict results](evaluation/v3_results/conflict_benchmark_details.json)
- [Conflict benchmark summary](evaluation/v3_results/conflict_benchmark_summary.json)

The generated PDFs are synthetic test fixtures, not real scientific findings. The evaluation covers PDF-to-RAG-pipeline execution, not HTTP or Streamlit integration. The small controlled sample does not establish general conflict detection accuracy; quotation presence and expected-value matching do not independently prove full semantic correctness. Raw retrieval recall was not measured separately.

### 8. Full Comparative Benchmark (In Progress)

The historical V1 benchmark completed 40 questions with 82.50% status accuracy. A checkpointed HTTP benchmark now evaluates the frozen V2 release (`v2.0.0`, commit `68d1150`) and V3 in Lite mode using identical PDF fingerprints and the same 40-question dataset.

At the last confirmed checkpoint, V2 completed 21/40 questions and V3 completed 5/40. Both runs were interrupted by Gemini service failures. These unequal subsets are not a valid final head-to-head comparison. Historical V1 results are retrospective, not a controlled rerun. Final comparative and cache performance results remain pending.

| Metric | V1 historical | V2 partial | V3 pre-auth partial |
|---|---:|---:|---:|
| Completed questions | 40/40 | 21/40 | 5/40 |
| Correct statuses | 33 | 18 | 5 |
| Status agreement | 82.50% | 85.71% | 100% |
| Mean server latency | 12.832s | 5.208s | 4.111s |
| Mean HTTP latency | Not measured | 5.329s | 4.158s |

Do not interpret these unequal subsets as an overall improvement. The benchmark checkpoints must be resumed against the original pre-authentication implementation (local tag `v3-pre-auth-benchmark`, if created) and frozen V2 worktree. The later authenticated and expanded retrieval release is a different configuration. Retry replacement may omit earlier failed attempts from usage totals. Preserve the original checkpoints; do not clear production user caches for benchmarking.

### 9. Docker Deployment and Automated CI

CiteGuard provides separate Python 3.11 Slim containers for FastAPI and Streamlit, orchestrated by Docker Compose. The frontend connects to the backend through the internal Compose network. Host ports are bound to loopback, and named volumes preserve application data.

```mermaid
flowchart TD
    U[Local Browser] --> F[Streamlit - 8501]
    F --> B[FastAPI - 8000]
    B --> P[(PDF Volume)]
    B --> C[(Processed Evidence Volume)]
    B --> S[(SQLite and Table Evidence Volume)]
    B --> G[Gemini for Ordinary RAG]
```

#### Cloud CI validation

| Metric | Recorded result |
|---|---|
| Workflow | CiteGuard Docker CI |
| Job | docker-smoke-test |
| Run | 1 |
| Result | Passed |
| Duration | 1 minute 53 seconds |
| Local Docker installation | Not required for CI |

The successful GitHub Actions job validates image builds, Compose startup, backend and frontend health, the eight-document corpus (103 pages and 473 chunks), registry integrity and an offline numerical reasoning request yielding 60.7 million parameters with zero external LLM calls. The workflow also performs container cleanup.

[View GitHub Actions](https://github.com/codewithtrisha09/CiteGuard/actions/workflows/docker-ci.yml).

#### Limitations

Cloud smoke testing is not public production deployment or exhaustive integration testing. Dependency versions are unpinned. Persistent-volume migration and restart persistence testing remain outstanding. Authentication and lightweight monitoring were subsequently added and selected checks passed in later CI runs. The application should not be publicly exposed.

### 10. Authentication and Multi-User Isolation

The authenticated API creates independent workspaces under `storage/workspaces/<user_id>/`, each with its own PDFs, processed evidence, registry, query history and answer cache. New accounts start empty. The original development corpus is retained separately. The public approved numerical evidence store is only usable when matching source PDFs are present in the current workspace and pass source validation.

```mermaid
flowchart TD
    U[Streamlit user] --> A[Bearer session authentication]
    A --> W[Authenticated workspace]
    W --> P[Private PDFs and chunks]
    W --> D[Private SQLite history and cache]
    P --> R[Expanded Lite retrieval]
    R --> V[Generation and verification]
    A --> S[(Account and session database)]
```

Passwords use salted PBKDF2-SHA256 (600,000 iterations); session tokens are stored as digests, expire after eight hours and can be revoked. Conversation context is browser-session scoped and cleared on account switching. Local tests: 6/6 authentication and isolation tests, 8/8 reported live acceptance checks. The selected combined suite subsequently passed 147/147. This is not an independent security audit. HTTPS, rate limiting, account recovery and comprehensive concurrency/security testing remain outstanding.

### 11. Lightweight Operational Monitoring

Backend operator logs emit JSON events `http_request`, `provider_attempt` and `answer_outcome`. Request identifiers correlate events and are returned as `X-Request-ID` on normal responses. HTTP status and scientific answer status are tracked separately. Provider attempts record failure category, duration and fallback recovery. New telemetry excludes raw request bodies, credentials, account IDs and question text; existing logs still require restricted access.

```mermaid
flowchart LR
    Q[API request] --> I[Request ID]
    I --> H[HTTP event]
    I --> P[Provider attempt events]
    I --> A[Answer outcome event]
    H --> L[Operator logs]
    P --> L
    A --> L
```

| Validation | Result |
|---|---|
| Monitoring unit tests | 3/3 |
| Combined regression suite | 147/147 in 12.54s |
| Live health request | OK, version 3.0.0-dev, Lite |
| X-Request-ID | Returned |
| Latest Docker CI, run #5 | Passed, 1m 43s |

Inspect logs with `docker compose logs backend` or the Uvicorn terminal. No global operational metrics endpoint is exposed to ordinary users. Persistent metrics, alerting, external uptime monitoring and independent security auditing are not included. Unhandled exceptions may not carry the request ID header.

### Additional evaluation: unseen scientific PDF and query expansion

An unseen copy of *Attention Is All You Need* was uploaded into a workspace also containing EfficientNet. The original eight-question development evaluation yielded six supported correct answers, one correct abstention and one false abstention (7/8 expected outcomes). The parameter count was recovered by explicitly mentioning Table 3, but the original wording still failed until retrieval was upgraded.

| Question | Initial outcome |
|---|---|
| Transformer contribution | Supported |
| Base attention heads | Supported: 8 |
| Attention mechanism comparison | Supported |
| Dot-product scaling | Supported |
| WMT14 English–German BLEU | Supported: 28.4 |
| Big model parameters | False abstention |
| Optimizer | Supported: Adam |
| ImageNet accuracy | Correct abstention |

The relevant page 9 chunk was flattened into paragraph text, using `params` and `big`. Baseline BM25 missed it in the top ten; scientific keyword expansion recovered it at rank 2. The implemented expansion plus reciprocal rank fusion recovered it at rank 5 in the offline experiment. After integration, the original natural-language question returned 213 million parameters with a page 9 citation. No paper-specific production rule was added. The original 7/8 score is retained; a complete post-upgrade rerun and independent citation audit have not been performed. A repeated unsupported question also encountered a Gemini service error.

| Retrieval configuration | Source Recall@5 | Complete coverage | Source MRR | Mean latency |
|---|---:|---:|---:|---:|
| BM25 | 91.38% | 86.21% | 0.8736 | 3.91ms |
| Expanded BM25 + RRF | 91.38% | 86.21% | 0.8736 | 8.13ms |
| Diverse BM25 | 96.55% | 96.55% | 0.8908 | 11.65ms |
| Diverse Expanded BM25 | 96.55% | 96.55% | 0.8908 | 20.48ms |

Across 29 answerable development questions and 116 retrieval experiments, both expansion comparisons had zero source-recall regressions and zero aggregate improvements. Cross-document recall remained 100% with diversity. The additional mean latency was 8.83ms for the diverse configuration. Expansion uses no additional LLM calls; ordinary RAG still requires Gemini. Source-level recall does not measure exact passage relevance or answer correctness.

```bash
python evaluation/query_expansion_benchmark.py
python -m pytest tests/test_scientific_query_expander.py tests/test_lite_retriever.py -v
```

[Benchmark summary](evaluation/v3_results/query_expansion/summary.json) · [Detailed results](evaluation/v3_results/query_expansion/details.json). Generalization beyond this one additional scientific paper remains unestablished.

### New API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/documents/{id}/pages/{page}/highlight` | Render highlighted supporting evidence |
| GET | `/cache/stats` | Retrieve answer cache statistics |
| DELETE | `/cache` | Clear cached answers |
| GET | `/registry/status` | Registry and corpus integrity diagnostics |

### V3 Development Progress

**10 of 11 milestones completed (90.91%).**

- [x] Interactive PDF evidence highlighting
- [x] Corpus-aware answer caching
- [x] Automated document registry initialization
- [x] Context-aware conversational retrieval
- [x] Improved scientific table reconstruction (verified EfficientNet scope)
- [x] Deterministic numerical reasoning (verified EfficientNet scope)
- [ ] Full comparative benchmark
- [x] End-to-end conflicting PDF evaluation (controlled synthetic corpus)
- [x] Docker-based deployment and cloud CI smoke testing
- [x] Authentication and multi-user isolation (development validation)
- [x] Lightweight operational monitoring

V3 is feature-frozen at release-candidate stage. Selected local regression tests and Docker CI have passed. Full comparative benchmarking, comprehensive security validation and public deployment remain pending.

---

## Version History

### V1 — Reliable Scientific RAG Engine

- Fixed eight-document research corpus.
- Structure-aware PDF ingestion.
- Persistent FAISS indexing.
- Hybrid retrieval and cross-encoder reranking.
- Structured answer generation.
- Citation and evidence validation.
- Explicit abstention and ambiguity handling.
- Forty-question benchmark.
- Original-page quotation audit.
- Controlled conflict evaluation.
- Detailed failure analysis.

### V2 — End-to-End Research Intelligence Platform

- Resource-aware execution profiles.
- Scientific terminology expansion and sparse rank fusion in the authenticated Lite web API.
- Standard-library BM25 retrieval.
- Dynamic PDF document management.
- SQLite document registry.
- Document-diverse retrieval.
- FastAPI REST backend.
- Streamlit research workspace.
- Interactive PDF page rendering.
- Persistent query history.
- Live system analytics.
- Lightweight local execution.
- Expanded automated testing.

### V3 — Advanced Research Intelligence (Release Candidate)

- Interactive evidence highlighting.
- Corpus-aware answer caching.
- Automated registry initialization and corpus integrity checks.
- Bounded conversational query rewriting.
- Hybrid scientific table reconstruction and audited local lookups.
- Deterministic numerical calculations and constrained ranking with operand citations.
- End-to-end synthetic PDF conflict evaluation with checkpointed results and original-page citation audits.
- Docker Compose containerization and successful GitHub Actions cloud smoke testing.
- Authenticated private research workspaces.
- Scientific query expansion and unseen-document evaluation.
- Structured operational monitoring and provider fallback tracking.

---

## Limitations

- Scientific PDF parsing remains heuristic.
- Verified local table lookup is limited to 32 audited EfficientNet cells; corpus-wide extraction and general numerical reasoning remain incomplete.
- Scanned PDFs without extractable text require OCR, which is not currently implemented.
- Exact quotation validation may cause false abstentions.
- Semantic verification relies on an LLM and is not infallible.
- Cross-document evidence coverage remains imperfect.
- Conflict detection is limited to retrieved evidence. The six-case synthetic benchmark passed five cases; ambiguity status classification remains imperfect.
- Full gold-passage annotation is incomplete.
- The complete V2 pipeline has not undergone a full comparative benchmark.
- External Gemini API availability affects latency and reliability.
- Web conversation resolution is rule-based and session-scoped; general-purpose conversational retrieval remains incomplete.
- The web application currently uses Lite retrieval.
- Dynamic corpus changes require rebuilding neural indexes for Standard and Full profiles.
- The application supports authenticated local multi-user workspaces; production security is not established.
- HTTPS, rate limiting, account recovery and comprehensive security auditing remain outstanding.
- Unseen-document evaluation covers one additional paper; generalization across domains is not established.
- Monitoring is log-based, without persistent metrics or automated alerts.
- Docker CI validates startup and selected smoke tests, not public deployment or production security.
- Comparative evaluation remains incomplete due to external Gemini failures.

---

## Future Roadmap

- [x] Scientific PDF ingestion
- [x] Metadata-preserving chunking
- [x] Hybrid retrieval
- [x] Citation validation
- [x] Semantic evidence verification
- [x] Explicit abstention
- [x] Ambiguity handling
- [x] Controlled conflict detection
- [x] Resource-aware execution profiles
- [x] Lightweight local execution
- [x] Dynamic document management
- [x] FastAPI backend
- [x] Streamlit frontend
- [x] Original PDF page viewer
- [x] Persistent query history
- [x] Evidence highlighting on PDF pages
- [x] Context-aware conversational retrieval
- [x] Improved scientific table reconstruction (verified EfficientNet scope)
- [x] Corpus-aware answer caching
- [x] Deterministic numerical reasoning (verified EfficientNet scope)
- [ ] Full V1 versus V2 versus V3 comparative benchmark
- [x] End-to-end conflicting PDF evaluation (controlled synthetic corpus)
- [x] Automated document registry initialization
- [x] Docker-based deployment and cloud CI smoke testing
- [x] Authentication and multi-user isolation (development validation)
- [x] Lightweight operational monitoring

---

### Post-release priorities

- [ ] Resume the pinned comparative benchmark and evaluate the final authenticated release separately.
- [ ] Broader unseen-document and gold-passage evaluation.
- [ ] General scientific table reasoning and OCR.
- [ ] Production security hardening, persistent monitoring and deployment validation.

---

## Security and Privacy

CiteGuard is designed for local research workflows.

API credentials, local query history, `storage/auth.db*` and `storage/workspaces/` are excluded from version control. Do not commit private PDFs, session tokens or operational logs.

For ordinary RAG, retrieved evidence passages and user questions are sent to the configured external LLM provider for generation and verification. Supported verified table lookups and numerical calculations execute locally without external LLM requests.

Users should only upload documents that they are authorized to process and transmit.

The application includes development authentication and workspace isolation, but should not be exposed publicly without HTTPS, rate limiting, hardened deployment configuration and independent security review.

---

## Author

**Trisha Shetty**

AI/ML Developer | Computer Vision | Generative AI | NLP

[GitHub](https://github.com/codewithtrisha09)

---

## Acknowledgements

This project builds upon open scientific research and the following technologies:

- Google Gemini
- Sentence Transformers
- FAISS
- PyTorch
- PyMuPDF
- pdfplumber
- FastAPI
- Streamlit
- SQLite

The original research papers are credited to their respective authors.

---

<p align="center">
  <strong>CiteGuard — Retrieve. Verify. Cite.</strong>
</p>

<p align="center">
  Building AI systems that know when not to answer.
</p>
