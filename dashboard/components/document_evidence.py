"""Document Evidence & Hybrid Retrieval Component for FinPulse Dashboard."""

import streamlit as st

from app.document.extractor import DocumentProcessingError
from app.schemas.base import DataProvenance
from app.schemas.nlp import TextSentimentRequest
from app.schemas.retrieval import RetrievalMode, RetrievalQuery
from app.services import chunk_store, document_service, gemini_service, nlp_service, retrieval_service
from dashboard.theme import badge_model_prediction, badge_retrieved_evidence


def _render_upload_box(key_prefix: str = ""):
    """Upload PDFs (soft copies) into the same ingestion pipeline used by the API."""
    with st.expander("📤 Submit documents (PDF)", expanded=False):
        files = st.file_uploader(
            "Submit here",
            type=["pdf"],
            accept_multiple_files=True,
            help="Text and tables are extracted with page numbers preserved, then indexed for search.",
            key=f"{key_prefix}doc_uploader",
        )
        provenance = st.selectbox(
            "Data provenance:",
            options=[p.value for p in DataProvenance],
            index=0,
            help="Mark synthetic/prototype files so they are never presented as real data.",
            key=f"{key_prefix}doc_prov_select",
        )
        if st.button("Ingest documents", disabled=not files, key=f"{key_prefix}doc_ingest_btn"):
            for f in files:
                try:
                    doc = document_service.ingest_pdf(f.getvalue(), f.name, DataProvenance(provenance))
                    st.success(
                        f"{f.name}: {doc.metadata.num_pages} pages, {doc.metadata.num_chunks} chunks indexed."
                    )
                except DocumentProcessingError as exc:
                    st.error(f"{f.name}: {exc}")

        docs = chunk_store.list_documents()
        if docs:
            st.caption(f"{len(docs)} document(s) indexed:")
            st.dataframe(
                [{"File": d.source_filename, "Pages": d.num_pages, "Chunks": d.num_chunks} for d in docs],
                hide_index=True,
                width="stretch",
            )


def render_document_evidence(key_prefix: str = ""):
    st.subheader("📄 Document Intelligence & Grounded Evidence")
    st.markdown(
        "Audit extracted SEC filings and financial disclosures using hybrid lexical (BM25) "
        "and dense semantic vector retrieval with FinBERT sentiment enrichment."
    )

    badge_retrieved_evidence("All figures and claims are grounded in exact page citations")

    _render_upload_box(key_prefix=key_prefix)

    col1, col2 = st.columns([3, 1])
    with col1:
        query_text = st.text_input(
            "Financial Terminology / Query:",
            value="credit losses macro inflation revenue liquidity",
            help="Search indexed financial filings for disclosures, risk factors, or footnotes.",
            key=f"{key_prefix}doc_query",
        )
    with col2:
        top_k = st.slider("Top Results (k):", min_value=1, max_value=10, value=3, key=f"{key_prefix}doc_top_k")

    mode_select = st.radio(
        "Retrieval Engine Mode:",
        options=["hybrid", "bm25", "vector"],
        format_func=lambda x: {
            "hybrid": "Reciprocal Rank Fusion (BM25 + Vector)",
            "bm25": "BM25 Lexical (Exact Terminology)",
            "vector": "Dense Vector (FAISS / MiniLM)",
        }[x],
        horizontal=True,
        key=f"{key_prefix}doc_mode_select",
    )

    if st.button("🔍 Search Disclosures", width="stretch", key=f"{key_prefix}doc_search_btn"):
        with st.spinner("Executing hybrid retrieval and FinBERT sentiment inference..."):
            mode_enum = RetrievalMode(mode_select)
            query_obj = RetrievalQuery(query=query_text, top_k=top_k, mode=mode_enum)
            res = retrieval_service.search(query_obj)

            if not res.results:
                st.info("No matching document passages found. Try broader financial terms or upload a filing in Phase 2.")
            else:
                st.success(f"Retrieved {len(res.results)} evidence passages across indexed filings.")
                if gemini_service.is_gemini_configured():
                    answer = gemini_service.answer_document_question(query_text, res.results)
                    if answer:
                        st.markdown("#### ✨ Gemini 2.5 Flash Grounded Synthesis")
                        st.info(answer)

                for item in res.results:
                    with st.container(border=True):
                        # Metadata Header
                        c1, c2, c3 = st.columns([2, 1, 1])
                        with c1:
                            st.markdown(f"**Source:** `{item.source_filename}` | **Page:** `{item.page_number}`")
                        with c2:
                            st.markdown(f"**Rank:** `#{item.rank}` | **Score:** `{item.score:.4f}`")
                        with c3:
                            badge_retrieved_evidence(f"Page {item.page_number}")

                        # Passage text
                        st.markdown(f"> *\"{item.text}\"*")

                        # Real-time sentiment tagging
                        try:
                            s_res = nlp_service.analyze_text(item.text)
                            sent_color = {
                                "positive": "#10b981",
                                "neutral": "#6b7280",
                                "negative": "#ef4444",
                            }[s_res.label.value]

                            st.markdown(
                                f"<span style='color:{sent_color}; font-weight:600;'>"
                                f"Sentiment: {s_res.label.value.upper()} (Confidence: {s_res.confidence:.1%})</span>",
                                unsafe_allow_html=True,
                            )
                        except Exception:
                            pass
