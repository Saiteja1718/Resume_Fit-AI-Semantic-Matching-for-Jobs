from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Tuple
import re

_model = None

def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        # Small, fast, good enough for demo-quality matching
        _model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    return _model

def _clean_keywords(text: str) -> List[str]:
    # crude keyword extraction for “missing items”
    text = text.lower()
    text = re.sub(r"[^a-z0-9#+\.\- ]", " ", text)
    toks = [t for t in text.split() if len(t) > 2]
    return list(dict.fromkeys(toks))  # unique, order-preserving

def embed(texts: List[str]) -> np.ndarray:
    m = get_model()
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
