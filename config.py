from pathlib import Path
 
BASE_DIR = Path(__file__).resolve().parent
 
PDF_DIR = BASE_DIR / "data" / "pdfs"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
INDEX_DIR = BASE_DIR / "indexes"
 
CHUNKS_PATH = PROCESSED_DIR / "chunks.json"
FAISS_PATH = INDEX_DIR / "faiss.index"
METADATA_PATH = INDEX_DIR / "metadata.json"
MANIFEST_PATH = INDEX_DIR / "manifest.json"
 
EMBEDDING_MODEL = (
    "sentence-transformers/all-MiniLM-L6-v2"
)
 
RERANKER_MODEL = (
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)
 
DEVICE = "cpu"
 
DENSE_TOP_K = 20
SPARSE_TOP_K = 20
FUSION_TOP_K = 15
FINAL_TOP_K = 5
 
RRF_K = 60
EMBEDDING_BATCH_SIZE = 32

# Generation configuration

GEMINI_MODEL = "gemini-2.5-flash"

GENERATION_TEMPERATURE = 0.0

CONTEXT_TOP_K = 6

MAX_CONTEXT_CHUNKS = 12

MAX_SUBQUERIES = 3

MAX_OUTPUT_TOKENS = 4096



# Generation configuration

GEMINI_MODEL = "gemini-2.5-flash"

GENERATION_TEMPERATURE = 0.0

CONTEXT_TOP_K = 8

MAX_CONTEXT_CHUNKS = 18

MAX_SUBQUERIES = 4

MAX_OUTPUT_TOKENS = 4096



# Generation configuration

GEMINI_MODEL = "gemini-2.5-flash"

GENERATION_TEMPERATURE = 0.0

CONTEXT_TOP_K = 8

MAX_CONTEXT_CHUNKS = 18

MAX_SUBQUERIES = 4

MAX_OUTPUT_TOKENS = 4096


# Generation configuration
GEMINI_MODEL = "gemini-2.5-flash"
GENERATION_TEMPERATURE = 0.0
CONTEXT_TOP_K = 8
MAX_CONTEXT_CHUNKS = 18
MAX_SUBQUERIES = 4
MAX_OUTPUT_TOKENS = 4096

