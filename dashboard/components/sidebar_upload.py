"""Sidebar Regulatory PDF Ingestion & Document Processing Widget for FinPulse."""

from pathlib import Path

import streamlit as st

from app.document.extractor import DocumentProcessingError
from app.schemas.base import DataProvenance
from app.services import chunk_store, document_service, gemini_service, retrieval_service


def render_sidebar_upload_widget(key_prefix: str = "sidebar_"):
    """Renders a compact, always-accessible PDF ingestion widget in the left sidebar."""
    with st.sidebar.expander("✨ Gemini 2.5 Flash AI Engine", expanded=False):
        if gemini_service.is_gemini_configured():
            st.success("🟢 Gemini 2.5 Flash API Key Active")
        else:
            st.info("⚪ Running in 100% Local Offline Mode")
        custom_key = st.text_input(
            "Override Gemini / Vertex API Key:",
            value="",
            type="password",
            help="Supports Google AI Studio (AIza...) or Vertex AI Express (AQ...) keys.",
            key=f"{key_prefix}gemini_key_input",
        )
        if custom_key:
            gemini_service.set_runtime_api_key(custom_key)
            st.caption("✅ Session API key override active.")

    with st.sidebar.expander("📤 Upload Regulatory Filings (PDF)", expanded=False):
        st.caption("Upload SEC 10-K, 10-Q, or annual report PDFs for extraction, table indexing, and hybrid RAG.")

        uploaded_files = st.file_uploader(
            "Choose PDF file(s):",
            type=["pdf"],
            accept_multiple_files=True,
            help="Extracts text, financial tables, and page coordinates into SQLite chunk store.",
            key=f"{key_prefix}pdf_uploader",
        )

        provenance_choice = st.selectbox(
            "Data Provenance:",
            options=[p.value for p in DataProvenance],
            index=0,
            help="Tag uploaded documents as REAL (audited), PROTOTYPE (sample), or SYNTHETIC.",
            key=f"{key_prefix}provenance_select",
        )

        if st.button("⚡ Ingest & Index Document(s)", disabled=not uploaded_files, width="stretch", key=f"{key_prefix}btn_ingest"):
            for f in uploaded_files:
                try:
                    with st.spinner(f"Parsing & indexing {f.name}..."):
                        doc = document_service.ingest_pdf(
                            f.getvalue(),
                            f.name,
                            DataProvenance(provenance_choice),
                        )
                        retrieval_service.reset_cache()
                        st.success(
                            f"✅ **{f.name}**: {doc.metadata.num_pages} pages, {doc.metadata.num_chunks} chunks indexed!"
                        )
                except DocumentProcessingError as exc:
                    st.error(f"❌ Error processing {f.name}: {exc}")

        sample_pdf_path = Path("data/synthetic/sample_filing.pdf")
        if sample_pdf_path.exists():
            if st.button("📥 Load Sample 10-K Filing", width="stretch", key=f"{key_prefix}btn_load_sample"):
                try:
                    with st.spinner("Indexing sample_filing.pdf..."):
                        doc = document_service.ingest_pdf(
                            sample_pdf_path.read_bytes(),
                            "sample_filing.pdf",
                            DataProvenance.PROTOTYPE,
                        )
                        retrieval_service.reset_cache()
                        st.success(
                            f"✅ **sample_filing.pdf**: {doc.metadata.num_pages} pages, {doc.metadata.num_chunks} chunks indexed!"
                        )
                except DocumentProcessingError as exc:
                    st.error(f"❌ Error indexing sample filing: {exc}")

        # Show live indexed documents summary
        try:
            docs = chunk_store.list_documents()
            if docs:
                total_chunks = sum(d.num_chunks for d in docs)
                st.markdown(f"**📚 Active Document Index:** `{len(docs)} files` ({total_chunks} chunks)")
                for d in docs:
                    st.caption(f"• `{d.source_filename}` ({d.num_pages} pp, {d.num_chunks} chunks)")
            else:
                st.caption("No custom PDFs uploaded yet. Click 'Load Sample 10-K Filing' above or upload a PDF.")
        except Exception:
            pass
