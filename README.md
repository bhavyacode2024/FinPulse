# ⚡ FinPulse: Financial Document Intelligence & Systemic Risk Assessment

> **B.Tech Final-Year Capstone Project | Final Prototype**  
> An integrated, multi-agent decision-support framework combining regulatory document extraction, domain-specific NLP, microprudential credit/market risk, macroprudential interbank contagion (DebtRank), forensic transaction graph intelligence (GraphSAGE), and deterministic guardrails.

---

## 🏛️ System Architecture

FinPulse implements a deterministic multi-agent orchestration architecture on top of **LangGraph**, where financial conclusions must satisfy mathematical invariants before being presented to human decision-makers.

```
FinPulse/
│
├── app/
│   ├── agents/                     # LangGraph Multi-Agent Orchestration
│   │   ├── graph.py                # StateGraph assembly & conditional branches
│   │   ├── state.py                # Global typed state & request/response contracts
│   │   └── router.py               # Deterministic task routing & guardrail loops
│   │
│   ├── document/                   # Document Intelligence & Extraction
│   │   ├── extractor.py            # PyMuPDF text & bounding box extraction
│   │   ├── chunker.py              # Page-bounded semantic paragraph chunking
│   │   └── tables.py               # Structured table extraction (pdfplumber)
│   │
│   ├── retrieval/                  # Hybrid RAG Engine
│   │   ├── bm25.py                 # BM25 Okapi lexical matching
│   │   ├── vector.py               # FAISS dense inner-product cosine search
│   │   └── hybrid.py               # Reciprocal Rank Fusion (RRF, k=60)
│   │
│   ├── nlp/                        # Financial NLP Evidence Extraction
│   │   └── finbert.py              # Domain-adapted FinBERT sentiment classifier
│   │
│   ├── risk/                       # Quantitative Risk Engines
│   │   ├── market/
│   │   │   └── monte_carlo.py      # Vectorized GBM Monte Carlo VaR & CVaR
│   │   ├── credit/
│   │   │   ├── lightgbm_model.py   # LightGBM classifier & credit rating tiers
│   │   │   └── shap_explainer.py   # TreeSHAP exact local attributions
│   │   └── systemic/
│   │       └── debtrank.py         # Battiston et al. DebtRank contagion dynamics
│   │
│   ├── graph/                      # Transaction Forensics & AML
│   │   ├── transaction_graph.py    # NetworkX fund flow & bipartite graphs
│   │   ├── fraud_detection.py      # Circular loop & fan-out structuring detector
│   │   └── graphsage.py            # Inductive GraphSAGE neural anomaly scorer
│   │
│   ├── guardrails/                 # Central Deterministic Validation Layer
│   │   ├── accounting.py           # Balance sheet identity: Assets ≈ Liab + Equity
│   │   ├── risk_checks.py          # Risk ordering: CVaR >= VaR; probability bounds
│   │   ├── evidence.py             # Grounded provenance & 1-based page citations
│   │   └── validator.py            # Central audit aggregator (PASS/FLAG/RERUN/BLOCK)
│   │
│   ├── schemas/                    # Strict Pydantic Data Contracts (extra='forbid')
│   │   ├── documents.py            # Document & chunking models
│   │   ├── risk.py                 # Market, credit, and systemic risk models
│   │   ├── graph.py                # Transaction & interbank network models
│   │   └── outputs.py              # Validation, provenance & health models
│   │
│   └── api/                        # REST API Layer (FastAPI)
│       └── main.py                 # FastAPI application & router endpoints
│
├── dashboard/                      # Interactive Decision-Support UI (Streamlit & Plotly)
│   ├── app.py                      # Multi-tab dashboard entry point
│   ├── theme.py                    # Epistemic legend styling & badges
│   └── components/                 # 9 modular visual analytics panels
│
├── data/
│   ├── raw/                        # Uploaded source PDFs
│   ├── processed/                  # Normalized extracts
│   └── synthetic/                  # Benchmark calibration datasets
│
├── tests/                          # 103 Unit & Integration Tests (100% Pass)
├── scripts/                        # Dataset generation & training scripts
├── .env.example                    # Environment variable configuration template
├── requirements.txt                # Pinned production dependencies
└── run.py                          # Development server launcher
```

---

## 🚀 Quickstart

### 1. Environment Setup
Requires **Python 3.11+** (tested on Python 3.12).

```bash
# Clone and enter workspace
git clone <repo-url>
cd FinPulse-Sem7-Minor-Prt

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration
Copy the configuration template to `.env`:
```bash
cp .env.example .env
```

| Key | Default | Description |
|---|---|---|
| `FINPULSE_PORT` | `8000` | FastAPI server port |
| `FINPULSE_HOST` | `127.0.0.1` | Server binding address |
| `FINPULSE_DATABASE_URL` | `sqlite:///data/finpulse.db` | SQLite database URI |
| `FINPULSE_EMBEDDING_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` | Dense embedding model |
| `FINPULSE_FINBERT_MODEL` | `ProsusAI/finbert` | FinBERT sentiment model |

---

## 🖥️ Running FinPulse (Single Activation Command)

FinPulse includes self-bootstrapping runners so you do **not** need to manually activate `.venv` every time:

### Option A: One-Command Bash Runner (Recommended)
```bash
./start.sh              # Activates .venv & launches BOTH API + Dashboard concurrently
./start.sh --dashboard  # Activates .venv & launches Dashboard only
./start.sh --api        # Activates .venv & launches FastAPI backend only
./start.sh --smoke      # Runs live subsystem smoke tests
./start.sh --test       # Runs the automated pytest suite
```

### Option B: Self-Bootstrapping Python Launcher
`run.py` automatically detects and switches into `.venv`:
```bash
./run.py                # Launches full dual-engine stack (API + Dashboard)
./run.py --dashboard    # Launches Dashboard only (http://localhost:8501)
```

### Option C: Single Keyword via Make
```bash
make                    # Launches full dual-engine stack
make dashboard          # Launches Dashboard only
make smoke              # Runs smoke tests
```

### Service URLs:
- **Streamlit Analytics Dashboard:** [http://localhost:8501](http://localhost:8501)
- **FastAPI Backend Server:** [http://127.0.0.1:8000](http://127.0.0.1:8000)
- **Interactive OpenAPI Documentation:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## 🏷️ Epistemic Status Badging System

In high-stakes financial regulation and enterprise risk, an AI system must never present hallucinated inferences as ground-truth facts. Every output displayed across FinPulse is stamped with an **Epistemic Badge**:

- 🟢 **Calculated Result**: Deterministic closed-form mathematical outcome (e.g., Monte Carlo VaR, DebtRank contagion, accounting equation).
- 🔵 **Model Prediction**: Machine learning inference subject to uncertainty (e.g., LightGBM default probability, GraphSAGE anomaly scores).
- 🟣 **Retrieved Evidence**: Direct passage from primary regulatory filings with immutable 1-based page coordinates.
- 🟡 **Synthetic Prototype**: Clearly labelled synthetic calibration benchmark; explicitly stated as not representing actual real-world entities.
- 🛑 **Guardrail Alert**: Violation caught by the deterministic guardrail verification layer.

---

## 🔬 Core Subsystems

### 1. Document Intelligence & Hybrid Retrieval (Phases 2 & 3)
- **PyMuPDF + pdfplumber**: Extracts textual paragraphs and complex tables while preventing text duplication across bounding boxes.
- **Strict 1-Based Page Preservation**: Chunks never span page boundaries, ensuring evidence can be physically verified in regulatory filings.
- **Reciprocal Rank Fusion (RRF, $k=60$)**: Combines exact lexical terminology (BM25) with semantic embeddings (`sentence-transformers/all-MiniLM-L6-v2` via FAISS).

### 2. Domain Financial NLP (Phase 4)
- Domain-adapted **ProsusAI/FinBERT** classifies passage sentiment into Positive, Negative, and Neutral.
- Attaches sentiment signals directly to retrieved document passages while preserving full document citation and page coordinates.

### 3. Market Risk & Monte Carlo Aladdin Engine (Phase 5)
- Vectorized Geometric Brownian Motion simulation over 1,000 to 100,000 price trajectories.
- Computes empirical Value-at-Risk ($\text{VaR}_\alpha$) and Conditional Value-at-Risk ($\text{CVaR}_\alpha$ / Expected Shortfall).
- **Axiomatic Invariant**: Deterministically guarantees $\text{CVaR} \ge \text{VaR}$ under the positive loss convention; automatically resamples if simulation tail anomalies occur.

### 4. Credit Risk & TreeSHAP Explainability (Phase 6)
- **LightGBM Binary Classifier** maps counterparty financial ratios (debt-to-equity, interest coverage) and behavioral features to probability of default (PD).
- Calibrated to institutional rating tiers: `AAA`, `AA`, `A`, `BBB`, `BB`, `B`, `CCC`, `D`.
- **TreeSHAP Attributions**: Computes local feature contributions for every decision, isolating the exact top risk drivers and mitigators.

### 5. Systemic Risk & DebtRank Contagion (Phase 7)
- Mathematical implementation of **Battiston et al. (2012)** interbank contagion.
- Impact matrix $\Lambda_{ij} = \frac{A_{ij}}{E_i}$ tracks nominal interbank exposures normalized by creditor capital buffers.
- Tracks marginal distress increments $\Delta h_j(t-1)$ round-by-round to model multi-hop cascade cascades without infinite circular feedback.
- Computes Systemic Vulnerability Index (SVI), aggregate DebtRank, and secondary bank blast radius.

### 6. Transaction Forensics & Inductive GraphSAGE (Phase 8)
- Algorithmic cycle detection identifies circular layering loops ($\text{length} \le 6$) and fan-out structuring topologies.
- Inductive **GraphSAGE 2-layer GNN** computes account anomaly scores without requiring transductive retraining.
- Strict compliance phrasing: classifies anomalies as *"suspicious pattern detected"* or *"requires investigation"*; never claims "confirmed fraud".

### 7. Deterministic Guardrails (Phase 9)
Central validation engine enforcing invariants:
1. **Accounting Identity**: $\text{Assets} \approx \text{Liabilities} + \text{Equity}$ ($\le 0.1\%$ PASS, $\le 5\%$ FLAG, $>5\%$ BLOCK).
2. **Coherent Risk Ordering**: $\text{CVaR} \ge \text{VaR}$.
3. **Evidence Citations**: Requires valid document ID and page $\ge 1$.
4. **Network Referential Integrity**: Validates all edge endpoints exist in graph; rejects dangling nodes and invalid self-loops.
5. **Model Domain Sanity**: Enforces probabilities in $[0.0, 1.0]$.
6. **Pydantic Schema Conformance**: Strict models configured with `extra="forbid"`.

### 8. Multi-Agent Orchestration (Phase 10)
- Assembled using **LangGraph** `StateGraph`.
- Global typed state [`FinPulseGraphState`](file:///Users/bhavyagupta/Desktop/FinPulse-Sem7-Minor-Prt/app/agents/state.py).
- Request analysis $\to$ Parallel dispatch $\to$ Systemic contagion fan-in $\to$ Guardrail audit $\to$ Conditional retry $\to$ Final synthesized response.
- Guardrails strictly execute before any final response can reach human analysts.

---

## 🎓 Viva & Academic Defense Cheatsheet

1. **Why not use an LLM for VaR or DebtRank?**
   *LLMs suffer from non-deterministic arithmetic hallucinations. FinPulse decouples stochastic reasoning: LLMs/transformers are used exclusively for document extraction and natural language comprehension, while all quantitative calculations (Monte Carlo, DebtRank, TreeSHAP) execute in deterministic, vectorized Python engines.*

2. **How does DebtRank avoid infinite cyclic reverberation in cyclic networks?**
   *FinPulse tracks marginal distress increments $\Delta h_j(t-1)$ rather than cumulative distress. Once an institution transmits distress, only new increments are broadcast. Capital loss is clamped at $h_i(t) \le 1.0$ (insolvency), ensuring monotonic convergence in finite steps.*

3. **Why use both BM25 and Vector Search?**
   *Financial disclosures contain exact alphanumeric codes, ticker symbols, and statutory terminology where dense embeddings often hallucinate near-synonyms. Reciprocal Rank Fusion ($k=60$) balances lexical precision with dense semantic conceptual search.*

4. **What prevents the agent from retrying forever?**
   *The conditional edge `route_guardrail_verdict` strictly evaluates `retry_count < max_retries` (default 2). If an invariant continues to fail, the workflow cleanly halts with `status="blocked"` and returns structured diagnostics.*

---

## 📜 Disclaimer
*FinPulse is an academic decision-support framework and research prototype developed for B.Tech Final-Year Capstone evaluation. It is not an autonomous financial trading system or licensed credit rating agency.*
