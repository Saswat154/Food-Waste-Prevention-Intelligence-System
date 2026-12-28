"""
Conversational AI Assistant powered by Gemini LLM, RAG, and live inventory tools.
"""

import streamlit as st
from pages.knowledge_base import get_vector_store
from rag.retrieval import generate_rag_response
from services.inventory_service import get_inventory_df


def render():
    st.title("💬 WasteWise AI Assistant")
    st.caption("Ask about at-risk products, expiry alerts, demand forecasts, donation eligibility, or uploaded policies.")

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("sources"):
                st.caption(f"Sources: {', '.join(msg['sources'])}")

    prompt = st.chat_input("Ask WasteWise AI (e.g., 'Which products are at risk today?')")
    if prompt:
        st.session_state.chat_messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Retrieving live inventory & knowledge base..."):
                vs = get_vector_store()
                chunks = vs.query(prompt, top_k=4)
                inv_df = get_inventory_df()
                res = generate_rag_response(prompt, chunks, inv_df, st.session_state.chat_messages)
                st.markdown(res["answer"])
                if res["sources"]:
                    st.caption(f"Sources: {', '.join(res['sources'])}")
                st.session_state.chat_messages.append(
                    {"role": "assistant", "content": res["answer"], "sources": res["sources"]}
                )
