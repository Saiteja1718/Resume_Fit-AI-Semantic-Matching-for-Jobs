import numpy as np
from typing import List, Tuple
import re
import os

EMBEDDING_BACKEND = os.environ.get("RESUME_FIT_EMBEDDING_BACKEND", "sentence-transformers")

_model = None

def get_model():
    global _model
    if _model is None:
        if EMBEDDING_BACKEND == "onnx":
            from fastembed import TextEmbedding
            _model = TextEmbedding(
                model_name="sentence-transformers/all-MiniLM-L6-v2",
                threads=1,
                providers=["CPUExecutionProvider"],
                cache_dir=os.environ.get("FASTEMBED_CACHE_PATH"),
            )
        elif EMBEDDING_BACKEND == "sentence-transformers":
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        else:
            raise ValueError(f"Unsupported embedding backend: {EMBEDDING_BACKEND}")
    return _model

def _clean_keywords(text: str) -> List[str]:
    # crude keyword extraction for “missing items”
    text = text.lower()
    text = re.sub(r"[^a-z0-9#+\.\- ]", " ", text)
    toks = [t for t in text.split() if len(t) > 2]
    return list(dict.fromkeys(toks))  # unique, order-preserving

def embed(texts: List[str]) -> np.ndarray:
    m = get_model()
    if EMBEDDING_BACKEND == "onnx":
        vectors = np.array(list(m.embed(texts, batch_size=1)))
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        return vectors / np.maximum(norms, 1e-12)
    return np.array(m.encode(texts, normalize_embeddings=True))

def cosine(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b))

def score_resume_vs_jd(resume_text: str, jd_text: str) -> Tuple[float, List[str]]:
    vecs = embed([resume_text, jd_text])
    score = cosine(vecs[0], vecs[1])     # [-1..1]
    pct = max(0.0, min(1.0, (score + 1) / 2)) * 100.0  # map to 0..100
    # “Missing” = keywords in JD that aren’t in resume (simple heuristic)
    res_kw = set(_clean_keywords(resume_text))
    jd_kw  = _clean_keywords(jd_text)
    missing = [k for k in jd_kw if k not in res_kw][:25]
    return round(pct, 2), missing
