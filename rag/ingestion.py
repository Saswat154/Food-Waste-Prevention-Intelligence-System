"""
PDF and text document ingestion, cleaning, and chunking for RAG.
"""

import re
from typing import List
from pypdf import PdfReader
from config import Config


def extract_text_from_pdf(file_obj) -> str:
    """Extract and clean text from an uploaded PDF file object."""
    reader = PdfReader(file_obj)
    pages_text: List[str] = []
    for page in reader.pages:
        raw = page.extract_text() or ""
        cleaned = re.sub(r"\s+", " ", raw).strip()
        if cleaned:
            pages_text.append(cleaned)
    return "\n".join(pages_text)


def chunk_text(text: str, chunk_size: int = Config.CHUNK_SIZE, overlap: int = Config.CHUNK_OVERLAP) -> List[str]:
    """Split text into overlapping character chunks."""
    if not text:
        return []
    chunks: List[str] = []
    start = 0
    length = len(text)
    while start < length:
        end = min(start + chunk_size, length)
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == length:
            break
        start = max(0, end - overlap)
    return chunks
