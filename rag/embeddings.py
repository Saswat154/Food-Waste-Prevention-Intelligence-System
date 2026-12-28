"""
Lightweight Hugging Face Sentence Transformer embedding wrapper with caching.
"""

from typing import List
import streamlit as st
from config import Config


@st.cache_resource(show_spinner=False)
def _load_embedding_model(model_name: str):
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(model_name)


def generate_embeddings(texts: List[str]) -> List[List[float]]:
    """Generate dense vector embeddings for a list of text chunks."""
    if not texts:
        return []
    model = _load_embedding_model(Config.EMBEDDING_MODEL)
    embeddings = model.encode(texts, show_progress_bar=False)
    return [emb.tolist() for emb in embeddings]
