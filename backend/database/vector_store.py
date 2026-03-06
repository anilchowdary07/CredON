"""
vector_store.py – FAISS-CPU Document Embedding Store

Stores sentence-level embeddings from ingested documents and supports
semantic search over financial / legal text chunks.
Guarded by EMBEDDINGS_ENABLED flag — skips silently when disabled.
"""
from __future__ import annotations

import logging
import os
import json
import pickle
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from config import EMBEDDINGS_ENABLED, VECTOR_DB_PATH, EMBEDDING_MODEL

logger = logging.getLogger(__name__)

# ── Optional imports ──────────────────────────────────────────────────────────
try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer
    ST_AVAILABLE = True
except ImportError:
    ST_AVAILABLE = False


_encoder: Optional[Any] = None
_index: Optional[Any] = None
_metadata: List[Dict] = []


def _get_encoder():
    global _encoder
    if _encoder is None and ST_AVAILABLE and EMBEDDINGS_ENABLED:
        logger.info("Loading embedding model: %s", EMBEDDING_MODEL)
        _encoder = SentenceTransformer(EMBEDDING_MODEL)
    return _encoder


def _get_index(dim: int = 384):
    global _index
    if _index is None and FAISS_AVAILABLE:
        index_path = os.path.join(VECTOR_DB_PATH, "index.faiss")
        if os.path.exists(index_path):
            _index = faiss.read_index(index_path)
        else:
            _index = faiss.IndexFlatL2(dim)
    return _index


def _save_index():
    if not FAISS_AVAILABLE or _index is None:
        return
    os.makedirs(VECTOR_DB_PATH, exist_ok=True)
    index_path = os.path.join(VECTOR_DB_PATH, "index.faiss")
    meta_path = os.path.join(VECTOR_DB_PATH, "metadata.pkl")
    faiss.write_index(_index, index_path)
    with open(meta_path, "wb") as f:
        pickle.dump(_metadata, f)


def _load_metadata():
    global _metadata
    meta_path = os.path.join(VECTOR_DB_PATH, "metadata.pkl")
    if os.path.exists(meta_path):
        with open(meta_path, "rb") as f:
            _metadata = pickle.load(f)


# ── Public API ────────────────────────────────────────────────────────────────

def add_documents(chunks: List[str], meta: List[Dict[str, Any]]) -> int:
    """
    Embed and add text chunks to the FAISS index.

    Parameters
    ----------
    chunks : list of text strings to embed
    meta   : parallel list of metadata dicts (job_id, source, etc.)

    Returns
    -------
    Number of vectors added, or 0 if embeddings disabled.
    """
    if not EMBEDDINGS_ENABLED:
        logger.debug("Embeddings disabled; skipping vector store add.")
        return 0
    if not ST_AVAILABLE or not FAISS_AVAILABLE:
        logger.warning("sentence-transformers or faiss-cpu not installed.")
        return 0

    encoder = _get_encoder()
    embeddings = encoder.encode(chunks, show_progress_bar=False)
    dim = embeddings.shape[1]
    index = _get_index(dim)

    _load_metadata()
    index.add(embeddings.astype(np.float32))
    _metadata.extend(meta)
    _save_index()
    return len(chunks)


def search(query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """
    Semantic search over stored document chunks.

    Returns
    -------
    List of dicts with 'text', 'score', and original metadata keys.
    """
    if not EMBEDDINGS_ENABLED:
        return []
    if not ST_AVAILABLE or not FAISS_AVAILABLE:
        return []

    encoder = _get_encoder()
    index = _get_index()
    if index is None or index.ntotal == 0:
        return []

    _load_metadata()
    q_emb = encoder.encode([query], show_progress_bar=False).astype(np.float32)
    distances, indices = index.search(q_emb, min(top_k, index.ntotal))

    results = []
    for dist, idx in zip(distances[0], indices[0]):
        if idx < 0 or idx >= len(_metadata):
            continue
        entry = dict(_metadata[idx])
        entry["distance"] = float(dist)
        results.append(entry)
    return results


def reset_index():
    """Clear the vector store (use between analysis jobs if needed)."""
    global _index, _metadata
    _index = None
    _metadata = []
    index_path = os.path.join(VECTOR_DB_PATH, "index.faiss")
    meta_path = os.path.join(VECTOR_DB_PATH, "metadata.pkl")
    for p in (index_path, meta_path):
        if os.path.exists(p):
            os.remove(p)
    logger.info("Vector store reset.")


def index_size() -> int:
    """Return number of vectors currently indexed."""
    if not FAISS_AVAILABLE or _index is None:
        return 0
    return _index.ntotal
