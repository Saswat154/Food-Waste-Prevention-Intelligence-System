"""
RAG Knowledge Base page: Upload PDFs, chunk, embed, index in ChromaDB, and query.
"""

import streamlit as st
from rag.ingestion import chunk_text, extract_text_from_pdf
from rag.vector_store import VectorStoreManager


def get_vector_store() -> VectorStoreManager:
    if "vector_store" not in st.session_state:
        st.session_state.vector_store = VectorStoreManager()
    if "uploaded_docs" not in st.session_state:
        st.session_state.uploaded_docs = {}
    return st.session_state.vector_store


def render():
    st.title("📚 RAG Knowledge Base")
    vs = get_vector_store()

    uploaded_pdf = st.file_uploader(
        "Upload Food Safety, Storage, Donation, or Inventory Policy PDF",
        type=["pdf"],
    )
    if uploaded_pdf and st.button("Process & Index Document", type="primary"):
        with st.spinner("Extracting text, chunking, and generating embeddings..."):
            text = extract_text_from_pdf(uploaded_pdf)
            chunks = chunk_text(text)
            count = vs.add_document_chunks(uploaded_pdf.name, chunks)
            st.session_state.uploaded_docs[uploaded_pdf.name] = count
            st.success(f"Indexed `{uploaded_pdf.name}` ({count} chunks).")

    if st.session_state.uploaded_docs:
        st.subheader("Indexed Documents")
        for fname, cnt in list(st.session_state.uploaded_docs.items()):
            c1, c2 = st.columns([4, 1])
            c1.write(f"📄 **{fname}** — {cnt} chunks")
            if c2.button("Delete", key=f"del_doc_{fname}"):
                vs.delete_document(fname)
                del st.session_state.uploaded_docs[fname]
                st.rerun()

    st.divider()
    st.subheader("🔍 Semantic Search Test")
    q = st.text_input("Query Knowledge Base", placeholder="What are the cold-chain storage rules for dairy?")
    if q:
        results = vs.query(q, top_k=3)
        if not results:
            st.info("No matching chunks found. Upload a PDF document first.")
        for r in results:
            st.markdown(f"**Source:** `{r['source']}` (Score: {r['score']})")
            st.caption(r["text"])
