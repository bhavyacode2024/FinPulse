"""RAG-Grounded Quant Programming Component for FinPulse Dashboard.

Inputs are pulled from indexed filings (with page citations). Anything not found in a
filing is shown as an assumption the user can edit. The generated script is runnable
and executes in a restricted sandbox.
"""

import pandas as pd
import streamlit as st

from app.services import gemini_service
from app.services.rag_programming_service import QUANT_TEMPLATES, rag_programming_service
from dashboard.theme import (
    badge_calculated,
    badge_retrieved_evidence,
    render_guardrail_badge,
)


def render_rag_programming(key_prefix: str = ""):
    st.subheader("💻 RAG-Grounded Quant Programming Sandbox")
    st.markdown(
        "Pick a financial model. Inputs are extracted from the filings you uploaded (with page citations); "
        "anything not found is marked as an **assumption** you can edit. Then generate and run the script."
    )
    badge_retrieved_evidence("Inputs traceable to file + page, or flagged as assumptions")

    template_options = {k: v["title"] for k, v in QUANT_TEMPLATES.items()}
    template_options["custom"] = "Custom ratios from indexed filings"

    with st.expander("⚙️ Model and Inputs", expanded=True):
        selected = st.selectbox(
            "Quantitative model:",
            options=list(template_options.keys()),
            format_func=lambda x: template_options[x],
            key=f"{key_prefix}rag_prog_template_select",
        )

        overrides: dict[str, float] = {}
        custom_prompt = None
        if selected == "custom":
            custom_prompt = st.text_input(
                "What do you want to compute?",
                value="liquidity and solvency ratios from the balance sheet",
                key=f"{key_prefix}rag_prog_custom_prompt",
            )
            st.caption("Uses only line items that were actually extracted from your indexed filings.")
        else:
            st.caption(QUANT_TEMPLATES[selected]["description"] + f"  (Look in: {QUANT_TEMPLATES[selected]['doc_hint']})")
            inputs = rag_programming_service.get_inputs(selected)
            cols = st.columns(2)
            for idx, inp in enumerate(inputs):
                with cols[idx % 2]:
                    overrides[inp.key] = st.number_input(
                        inp.label,
                        value=float(inp.value),
                        format="%.6g",
                        key=f"{key_prefix}rag_in_{selected}_{inp.key}",
                        help=inp.help,
                    )
                    if inp.source:
                        st.caption(f"✅ From `{inp.source.source_filename}` p.{inp.source.page_number} ({inp.source.unit})")
                    else:
                        st.caption("⚠️ Assumption: not found in indexed filings")

        use_gemini = st.checkbox(
            "✨ Synthesize script with Gemini 2.5 Flash (falls back to deterministic template if offline)",
            value=False,
            disabled=not gemini_service.is_gemini_configured(),
            key=f"{key_prefix}rag_prog_use_gemini",
        )

        generate = st.button(
            "⚡ Generate Script",
            width="stretch",
            key=f"{key_prefix}rag_prog_synth_btn",
        )

    code_key = f"{key_prefix}rag_prog_code_state"
    result_key = f"{key_prefix}rag_prog_result_state"

    if generate or code_key not in st.session_state:
        with st.spinner("Retrieving evidence and building script..."):
            result = rag_programming_service.synthesize_grounded_code(
                template_key=selected if selected != "custom" else None,
                custom_query=custom_prompt,
                overrides=overrides or None,
                use_gemini=bool(use_gemini and generate),
            )
            st.session_state[code_key] = result.synthesized_code
            st.session_state[result_key] = result

    result = st.session_state.get(result_key)
    citations = result.citations if result else []

    st.markdown("#### 📑 Evidence from Your Documents")
    if result:
        for note in result.notes:
            st.warning(note)
    if not citations:
        st.info("No indexed document evidence yet. Upload a PDF from the sidebar to ground the inputs.")
    else:
        cols = st.columns(min(3, len(citations)))
        for idx, c in enumerate(citations[:3]):
            with cols[idx]:
                with st.container(border=True):
                    st.markdown(f"**`{c.source_filename}`** · page {c.page_number}")
                    st.caption(f"score {c.score:.3f}")
                    st.markdown(f"> *{c.snippet[:160]}{'...' if len(c.snippet) > 160 else ''}*")

    st.markdown("---")
    st.markdown("#### 💻 Script (editable)")
    user_code = st.text_area(
        "Python financial model:",
        value=st.session_state.get(code_key, ""),
        height=320,
        key=f"{key_prefix}rag_prog_code_editor",
    )

    if st.button("▶️ Execute Script", width="stretch", key=f"{key_prefix}rag_prog_execute_btn"):
        with st.spinner("Running..."):
            st.session_state[f"{key_prefix}last_execution_output"] = rag_programming_service.execute_code_sandbox(user_code)

    out = st.session_state.get(f"{key_prefix}last_execution_output")
    if out:
        st.markdown("#### 📊 Results")
        r1, r2, r3 = st.columns(3)
        with r1:
            st.metric("Status", "Success" if out.success else "Error", delta=f"{out.execution_time_ms:.1f} ms")
        with r2:
            st.metric("Output variables", len(out.metrics))
            badge_calculated("Deterministic Python output")
        with r3:
            st.markdown("**Numeric guardrail:**")
            render_guardrail_badge(out.guardrail_action.value)
            st.caption(out.guardrail_message)

        with st.expander("🖥️ Console output", expanded=True):
            st.code(out.stdout or "(no output)", language="bash")

        scalars = {k: [v] for k, v in out.metrics.items() if not isinstance(v, (list, dict))}
        if scalars:
            st.dataframe(pd.DataFrame(scalars), width="stretch", hide_index=True)
        table = out.metrics.get("scenario_table")
        if isinstance(table, list):
            st.markdown("##### Scenario table")
            st.dataframe(pd.DataFrame(table), width="stretch", hide_index=True)
