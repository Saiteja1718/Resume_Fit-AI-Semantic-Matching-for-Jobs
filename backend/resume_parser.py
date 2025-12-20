import re
from pathlib import Path
from typing import Tuple
from PyPDF2 import PdfReader

def save_upload(file_bytes: bytes, filename: str, base: Path) -> Path:
    base.mkdir(parents=True, exist_ok=True)
    dest = base / filename
    dest.write_bytes(file_bytes)
    return dest

def extract_text_from_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    chunks = []
    for page in reader.pages:
        chunks.append(page.extract_text() or "")
    text = "\n".join(chunks)
    return normalize(text)

def normalize(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def preview(text: str, n=300) -> str:
    return (text[:n] + "…") if len(text) > n else text
