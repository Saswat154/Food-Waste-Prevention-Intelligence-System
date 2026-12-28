"""
ChromaDB vector store manager (ephemeral-safe for Render free tier).
Supports indexing, semantic search, deletion, and re-indexing.
"""

from typing import Any, Dict, List
import chromadb
from rag.embeddings import generate_embeddings


class VectorStoreManager:
    """Manages an in-memory ChromaDB collection for WasteWise AI."""

    def __init__(self, collection_name: str = "wastewise_docs"):
        self.client = chromadb.Client()
        self.collection_name = collection_name
        self.collection = self.client.get_or_create_collection(name=collection_name)

    def add_document_chunks(self, filename: str, chunks: List[str]) -> int:
        """Embed and store chunks for a document."""
        if not chunks:
            return 0
        embeddings = generate_embeddings(chunks)
        ids = [f"{filename}__chunk_{i}" for i in range(len(chunks))]
        metadatas = [{"source": filename, "chunk_index": i} for i in range(len(chunks))]
        self.collection.upsert(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas,
        )
        return len(chunks)

    def delete_document(self, filename: str) -> None:
        """Remove all chunks belonging to a specific document."""
        try:
            self.collection.delete(where={"source": filename})
        except Exception:
            pass

    def query(self, query_text: str, top_k: int = 4) -> List[Dict[str, Any]]:
        """Retrieve top_k relevant chunks with source metadata."""
        if self.collection.count() == 0:
            return []
        q_emb = generate_embeddings([query_text])[0]
        results = self.collection.query(
            query_embeddings=[q_emb],
            n_results=min(top_k, self.collection.count()),
        )
        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        output: List[Dict[str, Any]] = []
        for doc, meta, dist in zip(docs, metas, distances):
            output.append(
                {
                    "text": doc,
                    "source": meta.get("source", "Unknown"),
                    "chunk_index": meta.get("chunk_index", 0),
                    "score": round(1.0 / (1.0 + float(dist)), 4),
                }
            )
        return output
