import json
import hashlib
import time
 
import faiss
import numpy as np
 
from sentence_transformers import SentenceTransformer
 
from config import (
    CHUNKS_PATH,
    FAISS_PATH,
    METADATA_PATH,
    MANIFEST_PATH,
    INDEX_DIR,
    EMBEDDING_MODEL,
    EMBEDDING_BATCH_SIZE,
    DEVICE
)
 
 
def file_hash(path):
    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()
 
 
def embedding_text(chunk):
    return (
        f"Document: {chunk['filename']}\n"
        f"Section: {chunk['section_title']}\n"
        f"{chunk['text']}"
    )
 
 
class EmbeddingEngine:
 
    def __init__(self):
        self.model = SentenceTransformer(
            EMBEDDING_MODEL,
            device=DEVICE
        )
 
    def encode(self, texts, show_progress=False):
        vectors = self.model.encode(
            texts,
            batch_size=EMBEDDING_BATCH_SIZE,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=show_progress
        )
 
        return np.ascontiguousarray(
            vectors,
            dtype=np.float32
        )
 
 
def build_index():
    start = time.perf_counter()
 
    INDEX_DIR.mkdir(
        parents=True,
        exist_ok=True
    )
 
    if not CHUNKS_PATH.exists():
        raise FileNotFoundError(
            "Run ingest.py before building the index."
        )
 
    with CHUNKS_PATH.open(encoding="utf-8") as file:
        chunks = json.load(file)
 
    if not chunks:
        raise ValueError("No chunks available.")
 
    print(f"Loaded {len(chunks)} chunks.")
    print("Loading embedding model...")
 
    engine = EmbeddingEngine()
 
    texts = [
        embedding_text(chunk)
        for chunk in chunks
    ]
 
    print("Generating embeddings...")
 
    vectors = engine.encode(
        texts,
        show_progress=True
    )
 
    dimension = vectors.shape[1]
 
    # Normalized vectors + inner product
    # produce cosine similarity.
    index = faiss.IndexFlatIP(dimension)
 
    index.add(vectors)
 
    faiss.write_index(
        index,
        str(FAISS_PATH)
    )
 
    with METADATA_PATH.open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(
            chunks,
            file,
            indent=2,
            ensure_ascii=False
        )
 
    manifest = {
        "embedding_model": EMBEDDING_MODEL,
        "embedding_dimension": dimension,
        "total_vectors": index.ntotal,
        "chunks_sha256": file_hash(CHUNKS_PATH),
        "index_sha256": file_hash(FAISS_PATH),
        "metadata_sha256": file_hash(METADATA_PATH),
        "build_seconds": round(
            time.perf_counter() - start, 2
        )
    }
 
    with MANIFEST_PATH.open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(manifest, file, indent=2)
 
    return manifest