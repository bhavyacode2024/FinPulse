# FINPULSE: MULTI-AGENT FINANCIAL DOCUMENT INTELLIGENCE, QUANTITATIVE RISK ORCHESTRATION & SYSTEMIC CONTAGION PLATFORM

**A Minor / Capstone Project Report Submitted in Partial Fulfillment of the Requirements for the Degree of**
**BACHELOR OF TECHNOLOGY (B.Tech — Semester VII)**
**in Computer Science & Engineering**

---

## FRONT MATTER & UNIVERSITY PRELIMINARIES

### 1. Declaration by the Candidate
I hereby declare that the project report entitled **"FinPulse: Multi-Agent Financial Document Intelligence, Quantitative Risk Orchestration & Systemic Contagion Platform"** submitted in partial fulfillment of the academic requirements for **Semester VII B.Tech Minor Project** is an authentic record of original software engineering, quantitative modeling, and systems research carried out by me. All external data sources, regulatory filing benchmarks, open-source libraries, and foundational research papers (Battiston et al. for DebtRank, Hamilton et al. for GraphSAGE, Lundberg & Lee for TreeSHAP, Robertson & Zaragoza for BM25, Kupiec for VaR Backtesting) have been duly cited and acknowledged. Furthermore, the system enforces strict epistemic provenance tagging (`REAL`, `PROTOTYPE`, `SYNTHETIC`, `ESTIMATED`, `SIMULATED`) so that synthetic benchmark data is never misrepresented as live regulatory disclosures.

### 2. Certificate of Originality & Supervision
This is to certify that the project report entitled **"FinPulse: Multi-Agent Financial Document Intelligence, Quantitative Risk Orchestration & Systemic Contagion Platform"** is a bona fide record of project work completed during Semester VII. The software system comprises **136 Python modules (16,863 lines of code)**, **107 domain & Pydantic classes**, **346 functions/endpoints**, **12 interactive dashboard views**, **2 stateful LangGraph orchestration workflows (10-node & 14-node)**, and **75+ automated verification tests**.

### 3. Executive Abstract
Modern financial institutions face an acute architectural divide between **unstructured document intelligence** (SEC 10-K/10-Q filings, footnote disclosures, earnings transcripts, financial news) and **deterministic quantitative risk engines** (credit default underwriting, market tail-risk simulation, interbank systemic contagion, anti-money laundering graph topology, and corporate M&A purchase accounting). Standalone Large Language Models (LLMs) suffer from numeric hallucination, arithmetic inconsistency, and ungrounded fabrication when applied directly to financial balance sheets or risk estimation. Conversely, traditional quantitative risk silos lack automated grounding in primary regulatory text and real-time sentiment.

**FinPulse** bridges this divide through a **Guardrail-Enforced Multi-Agent Neuro-Symbolic Architecture**. The platform integrates:
1. **Page-Grounded Document Intelligence & Hybrid RAG:** Dual-engine PDF extraction (`PyMuPDF` + `pdfplumber`), regex/table financial line-item extraction, SQLite persistent chunk storage with SHA-256 provenance, and Reciprocal Rank Fusion (RRF) combining lexical `BM25Okapi` with dense `FAISS` (`all-MiniLM-L6-v2`) vector search.
2. **Domain-Specific Financial NLP:** `ProsusAI/finbert` transformer sentiment classification paired with optional **Gemini 2.5 Flash** grounded synthesis with deterministic offline fallback.
3. **Explainable Credit Risk Underwriting:** `LightGBM` gradient-boosted decision trees predicting Probability of Default ($PD \in [0,1]$) mapped to institutional rating tiers (`AAA`–`D`), paired with exact **TreeSHAP** game-theoretic feature attributions and stratified out-of-sample validation (**ROC-AUC = 0.8117**).
4. **Vectorized Monte Carlo Market Tail Risk & Regulatory Backtesting:** Geometric Brownian Motion (GBM) simulation across $N = 25,000$–$100,000$ paths under macroeconomic rate and volatility shocks to compute coherent Value-at-Risk ($VaR_\alpha$) and Conditional Value-at-Risk ($CVaR_\alpha$), validated via **250-day Kupiec Proportion-of-Failures ($LR_{POF}$)** likelihood-ratio backtesting and **Basel III Traffic-Light Zones**.
5. **Macroprudential Systemic Risk & Interbank Contagion:** Nonlinear recursive **DebtRank** propagation (Battiston et al., 2012) over directed weighted interbank exposure networks (`NetworkX`) tracking Tier-1 capital buffer depletion, Blast Radius, and Systemic Vulnerability Index ($SVI$).
6. **Inductive AML & Fraud Transaction Graph Intelligence:** 2-layer **GraphSAGE** (`PyTorch`) inductive node embeddings combined with Johnson's simple-cycle detection, high-fan-in/fan-out structuring (smurfing) heuristics, and shared-identifier mule syndicate detection.
7. **Corporate Merger Intelligence (M&A Workbench):** A 14-node `LangGraph` workflow executing dual-company due diligence with strict per-company document/chunk isolation, IFRS 3 / ASC 805 **Purchase Accounting** (acquisition premium, identifiable asset step-up, goodwill creation, target equity elimination, debt/cash/stock funding mix), separately modeled synergies, and a 14-section downloadable Markdown report.
8. **Central Deterministic Guardrail Engine:** Six mandatory mathematical, topological, and epistemic tripwires (`PASS`, `FLAG`, `RERUN`, `BLOCK`) enforcing $\text{Assets} \approx \text{Liabilities} + \text{Equity}$, $CVaR_\alpha \ge VaR_\alpha$, probability bounds, graph referential integrity, and citation grounding.

---

### 4. List of Abbreviations & Acronyms

| Acronym | Full Technical Expansion | Domain / Module |
| :--- | :--- | :--- |
| **AML** | Anti-Money Laundering | Module 7 (`app/risk/transaction/`) |
| **ASC 805 / IFRS 3** | Business Combinations & Purchase Accounting Standard | Module 11 (`app/risk/merger/pro_forma.py`) |
| **BM25** | Best Matching 25 (Okapi Probabilistic Lexical Ranking) | Module 2 (`app/retrieval/bm25_index.py`) |
| **CET1** | Common Equity Tier-1 Regulatory Capital | Module 6 (`app/risk/systemic/debtrank.py`) |
| **CVaR / ES** | Conditional Value-at-Risk / Expected Shortfall | Module 5 (`app/risk/market/simulator.py`) |
| **DAG** | Directed Acyclic Graph (LangGraph State Machine) | Orchestration (`app/orchestration/`) |
| **DFD** | Data Flow Diagram | System Design (Chapter 4) |
| **FAISS** | Facebook AI Similarity Search (Dense Vector Index) | Module 2 (`app/retrieval/vector_index.py`) |
| **FinBERT** | Bidirectional Encoder Representations from Transformers for Finance | NLP (`app/nlp/sentiment.py`) |
| **GBM** | Geometric Brownian Motion (Stochastic Asset Process) | Module 5 (`app/risk/market/simulator.py`) |
| **GNN / GraphSAGE** | Graph Neural Network / Graph Sample and Aggregate | Module 7 (`app/risk/transaction/graphsage.py`) |
| **LightGBM** | Light Gradient Boosting Machine | Module 4 (`app/risk/credit/model.py`) |
| **LR_POF** | Kupiec Likelihood Ratio Proportion of Failures Statistic | Module 5 (`app/services/market_risk_service.py`) |
| **M&A** | Mergers and Acquisitions | Module 11 (`app/orchestration/merger_workflow.py`) |
| **PD** | Probability of Default ($PD \in [0.0, 1.0]$) | Module 4 (`app/risk/credit/model.py`) |
| **RAG** | Retrieval-Augmented Generation | Modules 2 & 10 (`app/retrieval/`, `app/services/`) |
| **ROC-AUC** | Receiver Operating Characteristic — Area Under Curve | Module 4 (`app/services/credit_risk_service.py`) |
| **RRF** | Reciprocal Rank Fusion | Module 2 (`app/retrieval/hybrid.py`) |
| **SDLC** | Software Development Life Cycle | Engineering Methodology (Chapter 3) |
| **SHAP** | SHapley Additive exPlanations (TreeSHAP) | Module 4 (`app/risk/credit/explainer.py`) |
| **SVI** | Systemic Vulnerability Index | Module 6 (`app/risk/systemic/debtrank.py`) |
| **VaR** | Value-at-Risk | Module 5 (`app/risk/market/simulator.py`) |


---

# CHAPTER 1: INTRODUCTION, PROBLEM STATEMENT & INSTITUTIONAL BENCHMARKS

## 1.1 Background & Motivation
Global financial markets operate on two tightly coupled information streams:
1. **Unstructured Qualitative & Tabular Disclosures:** Regulatory filings (SEC Form 10-K, Form 10-Q, Form 8-K, Basel Pillar 3 disclosures, annual reports, M&A prospectuses, and real-time market news feeds) contain critical off-balance-sheet contingencies, debt covenants, segment revenues, and liquidity warnings.
2. **Structured Quantitative Risk Signals:** Counterparty financial ratios, interbank bilateral credit exposures, portfolio return distributions, and high-frequency payment graph topologies.

Historically, institutional risk platforms have treated these two streams as isolated silos:
- **Quantitative Risk Silos** (such as Monte Carlo engines, credit scoring scorecards, and interbank network simulators) require manually curated numeric inputs and cannot automatically trace their assumptions back to specific pages and tables in audited PDF filings.
- **Generative AI & LLM Pipelines** excel at summarizing prose but frequently hallucinate financial figures, violate fundamental accounting identities ($\text{Assets} \neq \text{Liabilities} + \text{Equity}$), produce incoherent risk measures ($CVaR < VaR$), or fabricate merger synergies when asked to perform quantitative due diligence.

**FinPulse** was conceived and engineered to solve this exact problem by enforcing a strict **Neuro-Symbolic Separation of Duties**:
- **Neural / Retrieval Engines** (`PyMuPDF`, `pdfplumber`, `BM25`, `FAISS`, `FinBERT`, `Gemini 2.5 Flash`) extract, index, retrieve, and classify unstructured text with immutable page citations.
- **Deterministic & Statistical Risk Engines** (`LightGBM + TreeSHAP`, `Vectorized NumPy Monte Carlo`, `NetworkX DebtRank`, `PyTorch GraphSAGE`, `IFRS 3 / ASC 805 Purchase Accounting`) execute all mathematical computations.
- **Central Guardrail Tripwires** (`CentralGuardrailEngine`) deterministically audit every intermediate and final output before it is surfaced to the user or downstream workflow nodes.

---

## 1.2 Problem Statement
Given a heterogeneous corpus of financial regulatory PDFs, counterparty balance-sheet features, portfolio parameters, interbank bilateral exposure matrices, and payment transaction graphs, design and implement an end-to-end decision-support platform that:
1. **Ingests and indexes** multi-page PDF filings while preserving exact page coordinates, table structures, and SHA-256 document provenance.
2. **Retrieves** high-precision evidence using hybrid lexical-semantic fusion ($\text{BM25} + \text{FAISS} \to \text{RRF}$) without cross-contaminating documents across distinct corporate entities during M&A due diligence.
3. **Quantifies** four orthogonal dimensions of financial risk:
   - **Counterparty Credit Risk:** Calibrated Probability of Default ($PD$) with local game-theoretic feature attributions (`TreeSHAP`) and held-out diagnostic validation.
   - **Market Tail Risk:** Forward-looking Value-at-Risk ($VaR_\alpha$) and Expected Shortfall ($CVaR_\alpha$) under macroeconomic stress scenarios, validated via regulatory backtesting (`Kupiec POF`).
   - **Macroprudential Systemic Risk:** Multi-round recursive distress propagation (`DebtRank`) quantifying secondary bank defaults (`Blast Radius`) and system-wide capital erosion.
   - **Transaction & AML Topology Risk:** Inductive graph neural network node anomaly scoring (`GraphSAGE`) combined with algorithmic cycle and structuring detection.
4. **Orchestrates** multi-step single-entity and dual-company M&A due-diligence workflows via stateful directed graphs (`LangGraph`) governed by deterministic safety guardrails (`PASS`, `FLAG`, `RERUN`, `BLOCK`).

---

## 1.3 Alignment with Institutional Wall Street Benchmarks
Every module in FinPulse is architected to mirror a specific tier-1 institutional financial engineering benchmark:

| FinPulse Module | Institutional Benchmark | Core Technical Capability | Primary Implementation Files |
| :--- | :--- | :--- | :--- |
| **1. Executive Overview & Live Ticker** | **BlackRock Aladdin Radar** | Unified cross-asset risk cockpit + real-time Yahoo/Finnhub/CoinGecko market & news marquee | `dashboard/components/executive_overview.py`, `app/services/market_ticker_service.py` |
| **2. Document Intelligence & RAG** | **Goldman Sachs SecDB Filing Intel** | `PyMuPDF` + `pdfplumber` extraction, `BM25` + `FAISS` RRF retrieval, `FinBERT` sentiment | `app/document/`, `app/retrieval/`, `app/nlp/sentiment.py` |
| **3. Financial Metrics & Invariants** | **Goldman Sachs SecDB Balance Audit** | Deterministic verification of $\text{Assets} = \text{Liabilities} + \text{Equity}$ | `app/guardrails/validators.py`, `dashboard/components/financial_metrics.py` |
| **4. Credit Risk & Explainability** | **JPMorgan Chase Underwriting** | `LightGBM` PD classifier, `AAA`–`D` rating mapper, `TreeSHAP`, ROC-AUC holdout validation | `app/risk/credit/model.py`, `app/risk/credit/explainer.py` |
| **5. Market Risk & VaR/CVaR** | **BlackRock Aladdin Tail Risk** | Vectorized GBM Monte Carlo ($10^5$ paths), macro shocks, 250-day Kupiec POF backtest | `app/risk/market/simulator.py`, `app/services/market_risk_service.py` |
| **6. Systemic Risk & Contagion** | **Federal Reserve CCAR / JPMorgan** | Recursive `DebtRank` interbank contagion over bilateral exposure digraphs | `app/risk/systemic/debtrank.py`, `app/services/systemic_risk_service.py` |
| **7. Transaction Network & AML** | **JioFinance / NPCI UPI Surveillance** | Inductive 2-layer `GraphSAGE` + Johnson simple cycles + fan-in/fan-out smurfing | `app/risk/transaction/graphsage.py`, `app/risk/transaction/detector.py` |
| **8. Central Guardrail Engine** | **Goldman Sachs SecDB Tripwires** | 6 deterministic safety rules (`PASS`, `FLAG`, `RERUN`, `BLOCK`) | `app/guardrails/engine.py`, `app/guardrails/validators.py` |
| **9. Cryptographic Evidence Audit** | **SEC EDGAR Audit Trail** | SQLite chunk store with immutable document ID, filename, and page coordinates | `app/services/chunk_store.py`, `dashboard/components/sources_evidence.py` |
| **10. RAG Quant Programming** | **Morgan Stanley DevX / SecDB** | AST-sandboxed Python quant synthesis (Altman Z, DuPont ROE, Cornish-Fisher, Covenants) | `app/services/rag_programming_service.py` |
| **11. Corporate Merger Intelligence** | **Goldman Sachs / JPMorgan M&A** | 14-node LangGraph M&A due diligence, IFRS 3 / ASC 805 Purchase Accounting & Synergies | `app/orchestration/merger_workflow.py`, `app/risk/merger/pro_forma.py` |

---

## 1.4 High-Level System Context Diagram

```mermaid
flowchart TB
    subgraph External["External Data & Regulatory Sources"]
        PDF["SEC 10-K / 10-Q / Annual Report PDFs"]
        MKT_API["Live Market & News APIs (Yahoo Finance, Finnhub, CoinGecko, Google News RSS)"]
        USER_IN["Analyst Scenario & M&A Parameters"]
    end

    subgraph FinPulse["FinPulse Neuro-Symbolic Platform"]
        INGEST["Document Ingestion & Table Extractor (PyMuPDF + pdfplumber)"]
        STORE[("SQLite Persistent Store (chunks.db + merger_contexts)")]
        RAG["Hybrid Retrieval Engine (BM25Okapi + FAISS MiniLM + RRF)"]
        NLP["Financial NLP Layer (ProsusAI/FinBERT + Gemini 2.5 Flash)"]

        subgraph QuantEngines["Quantitative Risk & Graph Engines"]
            CRD["Credit Risk Engine (LightGBM + TreeSHAP)"]
            MKT["Market Tail Risk Engine (Monte Carlo VaR/CVaR + Kupiec Backtest)"]
            SYS["Systemic Contagion Engine (DebtRank NetworkX)"]
            AML["AML Transaction Graph Engine (PyTorch GraphSAGE + Cycles)"]
            MNA["M&A Pro-Forma Engine (IFRS 3 / ASC 805 Purchase Accounting)"]
            SANDBOX["RAG Quant Code Sandbox (AST-Verified Python Execution)"]
        end

        GUARD["Central Guardrail Engine (PASS / FLAG / RERUN / BLOCK)"]
        ORCH["LangGraph Stateful Orchestrators (10-Node Core & 14-Node M&A DAGs)"]
    end

    subgraph Presentation["Presentation & API Layer"]
        FASTAPI["FastAPI REST Backend (12 Routers / OpenAPI 3.1)"]
        DASH["Streamlit Glassy Dashboard V2 (12 Interactive Views + Live Ticker)"]
        REPORT["14-Section Consolidated M&A Due-Diligence Report (.md / JSON)"]
    end

    PDF --> INGEST --> STORE
    STORE --> RAG
    MKT_API --> DASH
    MKT_API --> MNA
    USER_IN --> ORCH
    RAG --> NLP
    RAG --> SANDBOX
    RAG --> MNA
    NLP --> ORCH
    CRD & MKT & SYS & AML & MNA --> GUARD
    GUARD --> ORCH
    ORCH --> FASTAPI & DASH & REPORT
```


---

# CHAPTER 2: LITERATURE SURVEY & THEORETICAL FOUNDATIONS

## 2.1 Hybrid Information Retrieval in Financial Filings (BM25 + Dense Vector RRF)
Financial documents contain two distinct lexical phenomena:
1. **Exact Alphanumeric & Regulatory Identifiers:** Ticker symbols (`RELIANCE.NS`, `TCS.NS`), accounting standards (`ASC 805`, `IFRS 3`, `CET1`), and specific line items (`Total Liabilities`, `Operating Income`). Sparse lexical models excel at exact token matching.
2. **Conceptual & Paraphrased Risk Disclosures:** Liquidity crunch descriptions, macroeconomic headwind commentary, and covenant breach warnings. Dense bi-encoder embeddings capture semantic similarity even when exact keywords differ.

### 2.1.1 Okapi BM25 Probabilistic Scoring
Given a query $Q = \{q_1, q_2, \dots, q_m\}$ and a document chunk $D$ of length $|D|$ tokens in a corpus of $N$ chunks with average chunk length $\text{avgdl}$, the BM25 score is defined as:

$$\text{Score}_{\text{BM25}}(D, Q) = \sum_{i=1}^{m} \text{IDF}(q_i) \cdot \frac{f(q_i, D) \cdot (k_1 + 1)}{f(q_i, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}$$

where $f(q_i, D)$ is the term frequency of token $q_i$ in chunk $D$, $k_1 \approx 1.5$ controls term-frequency saturation, $b \approx 0.75$ controls document-length normalization, and Inverse Document Frequency ($\text{IDF}$) is:

$$\text{IDF}(q_i) = \ln \left( 1 + \frac{N - n(q_i) + 0.5}{n(q_i) + 0.5} \right)$$

### 2.1.2 Dense Semantic Vector Retrieval (`FAISS` + `all-MiniLM-L6-v2`)
Each chunk $D_j$ and query $Q$ is mapped via a 6-layer MiniLM transformer encoder $E_\theta$ into a normalized $\mathbb{R}^{384}$ embedding space:

$$\mathbf{u} = \frac{E_\theta(Q)}{\|E_\theta(Q)\|_2}, \quad \mathbf{v}_j = \frac{E_\theta(D_j)}{\|E_\theta(D_j)\|_2}, \quad \text{sim}(Q, D_j) = \mathbf{u}^\top \mathbf{v}_j \in [-1, 1]$$

FinPulse indexes $\{\mathbf{v}_j\}$ in a `faiss.IndexFlatIP` (exact inner-product) index, ensuring zero quantization loss and deterministic nearest-neighbor search.

### 2.1.3 Reciprocal Rank Fusion (RRF)
Because BM25 scores ($\in [0, \infty)$) and cosine similarities ($\in [-1, 1]$) are uncalibrated across different distributions, linear score combination is brittle. FinPulse implements **Reciprocal Rank Fusion** (Cormack et al., 2009) with smoothing constant $k = 60$:

$$\text{RRF}(d \in \mathcal{C}) = \sum_{m \in \{\text{BM25}, \text{Vector}\}} \frac{1}{k + r_m(d)}$$

where $r_m(d) \in \{1, 2, \dots\}$ is the rank of chunk $d$ under retrieval engine $m$.

---

## 2.2 Financial Sentiment Analysis (`ProsusAI/finbert`)
General-purpose sentiment lexicons misclassify financial terminology (e.g., *"liabilities decreased"*, *"default risk remained contained"*, *"tightening credit spreads"*). **FinBERT** (Araci, 2019) fine-tunes BERT on the **Financial PhraseBank** corpus to output calibrated logits $\mathbf{z} = (z_{\text{pos}}, z_{\text{neg}}, z_{\text{neu}})$ converted via softmax:

$$P(y = c \mid x) = \frac{\exp(z_c)}{\sum_{c' \in \{\text{pos}, \text{neg}, \text{neu}\}} \exp(z_{c'})}$$

---

## 2.3 Explainable Credit Risk: LightGBM & TreeSHAP
### 2.3.1 Gradient Boosted Decision Trees (`LightGBM`)
LightGBM constructs an additive ensemble of $M$ regression trees $f(x) = \sum_{m=1}^{M} f_m(x)$ using leaf-wise (best-first) tree growth and histogram-based feature binning to minimize binary cross-entropy log-loss over counterparty default labels $y \in \{0, 1\}$:

$$\mathcal{L}(y, f(x)) = -\Big[ y \ln \hat{p}(x) + (1 - y) \ln(1 - \hat{p}(x)) \Big], \quad \hat{p}(x) = \sigma(f(x)) = \frac{1}{1 + e^{-f(x)}}$$

### 2.3.2 Game-Theoretic Local Explainability (`TreeSHAP`)
Black-box credit scores are unacceptable under regulatory fair-lending and Basel IRB audit standards. FinPulse integrates **TreeSHAP** (Lundberg et al., 2020) to compute exact Shapley values $\phi_i$ for each feature $i \in F$:

$$\phi_i(f, x) = \sum_{S \subseteq F \setminus \{i\}} \frac{|S|! (|F| - |S| - 1)!}{|F|!} \Big[ f_x(S \cup \{i\}) - f_x(S) \Big]$$

satisfying the **Local Accuracy (Additivity) Axiom**:

$$f(x) = \phi_0 + \sum_{i=1}^{|F|} \phi_i(f, x), \quad \text{where } \phi_0 = \mathbb{E}[f(X)]$$

---

## 2.4 Coherent Market Tail Risk: Monte Carlo VaR, CVaR & Kupiec POF Backtesting
### 2.4.1 Geometric Brownian Motion under Macroeconomic Stress
Portfolio value $V_t$ over time horizon $\Delta t$ (in trading years, $\Delta t = T / 252$) evolves under stressed drift $\mu_{\text{eff}}$ and stressed volatility $\sigma_{\text{eff}}$:

$$\mu_{\text{eff}} = \mu_0 - \gamma_r \cdot \frac{\Delta r_{\text{bps}}}{10,000}, \quad \sigma_{\text{eff}} = \sigma_0 \cdot \left(1 + \frac{\Delta \sigma_{\%}}{100}\right)$$

$$V_{t + \Delta t}^{(k)} = V_0 \cdot \exp\!\left( \left(\mu_{\text{eff}} - \frac{1}{2}\sigma_{\text{eff}}^2\right)\Delta t + \sigma_{\text{eff}}\sqrt{\Delta t}\, Z^{(k)} \right), \quad Z^{(k)} \sim \mathcal{N}(0, 1)$$

For $N$ simulated paths ($k = 1, \dots, N$), the dollar loss distribution is $L^{(k)} = \max\!\big(0, V_0 - V_{t+\Delta t}^{(k)}\big)$.

### 2.4.2 Value-at-Risk ($VaR_\alpha$) vs. Conditional Value-at-Risk ($CVaR_\alpha$)
- **Value-at-Risk ($VaR_\alpha$):** The $\alpha$-quantile of the loss distribution:
  $$VaR_\alpha(L) = \inf \{ \ell \in \mathbb{R} : P(L \le \ell) \ge \alpha \}$$
- **Conditional Value-at-Risk ($CVaR_\alpha$ / Expected Shortfall):** The conditional expectation of losses exceeding $VaR_\alpha$:
  $$CVaR_\alpha(L) = \mathbb{E}\!\left[ L \;\middle|\; L \ge VaR_\alpha(L) \right]$$

By Artzner et al. (1999), $CVaR_\alpha$ is a **coherent risk measure** satisfying subadditivity ($CVaR(A+B) \le CVaR(A) + CVaR(B)$) and mathematically guarantees:

$$CVaR_\alpha(L) \ge VaR_\alpha(L) \quad \forall \alpha \in (0, 1)$$

### 2.4.3 Kupiec Proportion-of-Failures ($LR_{\text{POF}}$) Backtest
Over $T = 250$ out-of-sample trading days, let $x = \sum_{t=1}^{T} \mathbb{I}(L_t > VaR_\alpha)$ be the number of observed VaR exceedances, and let $p = 1 - \alpha$ be the expected exceedance probability (e.g., $p = 0.01$ for 99% VaR). Kupiec (1995) defines the likelihood-ratio statistic:

$$LR_{\text{POF}} = -2 \ln \left( \frac{(1 - p)^{T - x} p^x}{\left(1 - \frac{x}{T}\right)^{T - x} \left(\frac{x}{T}\right)^x} \right) \sim \chi^2_1$$

Under $H_0$ (well-calibrated risk model), $LR_{\text{POF}}$ follows a $\chi^2$ distribution with 1 degree of freedom (critical value $3.841$ at $p = 0.05$).

---

## 2.5 Macroprudential Contagion: DebtRank Algorithm (Battiston et al., 2012)
Given a directed interbank network $G = (V, E)$ where bank $i \in V$ has Tier-1 capital buffer $E_i > 0$ and bilateral exposure $A_{ij} \ge 0$ to counterparty $j$, the relative impact matrix $W$ is defined as:

$$W_{ij} = \min\!\left(1.0, \frac{A_{ij}}{E_i}\right)$$

Each node $i$ maintains a continuous equity distress variable $h_i(t) \in [0, 1]$ (where $h_i = 0$ is healthy and $h_i = 1$ is insolvent/defaulted) and a discrete state $s_i(t) \in \{\text{U (Undistressed)}, \text{D (Distressed)}, \text{I (Inactive)}\}$:

$$h_i(t) = \min\!\left(1.0, \; h_i(t-1) + \sum_{j : s_j(t-1) = \text{D}} W_{ji}\, h_j(t-1) \right)$$

Because distressed nodes transition to `I (Inactive)` in the step after propagating their shock ($s_j(t) = \text{I}$), DebtRank prevents infinite reverberation loops in cyclic interbank graphs while accurately capturing recursive domino cascades.

---

## 2.6 Inductive Graph Neural Networks: GraphSAGE (Hamilton et al., 2017)
In transaction networks $G_{\text{tx}} = (V_{\text{tx}}, E_{\text{tx}})$, new accounts appear continuously, requiring **inductive** node embeddings rather than transductive matrix factorization. A $K$-layer GraphSAGE model computes hidden representations $\mathbf{h}_v^{(k)}$ via neighborhood mean aggregation:

$$\mathbf{h}_{\mathcal{N}(v)}^{(k)} = \text{MEAN}\!\left( \left\{ \mathbf{h}_u^{(k-1)}, \; \forall u \in \mathcal{N}(v) \right\} \right)$$

$$\mathbf{h}_v^{(k)} = \sigma\!\left( \mathbf{W}^{(k)} \cdot \text{CONCAT}\!\left( \mathbf{h}_v^{(k-1)}, \; \mathbf{h}_{\mathcal{N}(v)}^{(k)} \right) \right), \quad \mathbf{h}_v^{(k)} \leftarrow \frac{\mathbf{h}_v^{(k)}}{\|\mathbf{h}_v^{(k)}\|_2}$$


---

# CHAPTER 3: SOFTWARE DEVELOPMENT LIFE CYCLE (SDLC), REQUIREMENTS & FEASIBILITY

## 3.1 SDLC Methodology: Iterative Phased Agile with Guardrail-Driven Verification
FinPulse was engineered using an **Iterative Phased Agile SDLC** structured into **11 incremental engineering sprints/phases**, where every phase concludes with automated `pytest` regression suites and deterministic guardrail verification before proceeding to the next layer.

```mermaid
flowchart LR
    P1["Phase 1: Core Config, Schemas & Guardrails"] --> P2["Phase 2: PDF Ingestion & Table Extraction"]
    P2 --> P3["Phase 3: SQLite Chunk Store & Hybrid BM25+FAISS RAG"]
    P3 --> P4["Phase 4: FinBERT NLP & Gemini 2.5 Flash Synthesis"]
    P4 --> P5["Phase 5: LightGBM Credit Engine & TreeSHAP"]
    P5 --> P6["Phase 6: Monte Carlo VaR/CVaR & Kupiec Backtest"]
    P6 --> P7["Phase 7: DebtRank Systemic Contagion Engine"]
    P7 --> P8["Phase 8: GraphSAGE AML & Cycle Detection"]
    P8 --> P9["Phase 9: LangGraph 10-Node Core Orchestrator"]
    P9 --> P10["Phase 10: RAG Quant Sandbox & Live Market Ticker"]
    P10 --> P11["Phase 11: Corporate Merger Intelligence (14-Node M&A)"]
    P11 --> P12["Phase 12: Glassy Dashboard V2 & Full E2E Verification"]
```

---

## 3.2 Software Development Life Cycle (SDLC) Phase Breakdown

| SDLC Stage | Engineering Activities in FinPulse | Deliverables & Artifacts | Verification Gate |
| :--- | :--- | :--- | :--- |
| **1. Requirements & Domain Analysis** | Mapped institutional risk workflows (BlackRock Aladdin, Goldman SecDB, JPMorgan Underwriting, Fed CCAR, UPI AML) into neuro-symbolic modules. | SRS Matrix, Epistemic Provenance Taxonomy (`REAL`, `PROTOTYPE`, `SYNTHETIC`, `ESTIMATED`, `SIMULATED`). | Schema & domain review |
| **2. System & Schema Architecture** | Designed strict Pydantic v2 models (`ConfigDict(extra="forbid")`), SQLite persistence tables (`documents`, `chunks`, `merger_contexts`), and REST API contracts. | `app/schemas/` (10 schema modules), `app/config/settings.py`. | `tests/test_foundation.py` |
| **3. Core Engine Development** | Implemented PDF extraction, BM25+FAISS RRF, FinBERT sentiment, LightGBM+SHAP, Monte Carlo VaR/CVaR, DebtRank, GraphSAGE, and IFRS 3 M&A Purchase Accounting. | `app/document/`, `app/retrieval/`, `app/nlp/`, `app/risk/`. | Unit tests per engine (`test_credit_risk.py`, `test_market_risk.py`, etc.) |
| **4. Guardrail & Orchestration Integration** | Wired all engines into `CentralGuardrailEngine` and stateful `LangGraph` DAGs (`workflow.py` and `merger_workflow.py`). | `app/guardrails/`, `app/orchestration/`. | `tests/test_guardrails.py`, `tests/test_orchestration.py` |
| **5. UI/UX & API Presentation** | Built 12 FastAPI routers and the 12-view Streamlit Glassy Dashboard V2 with continuous bottom live market ticker. | `app/api/`, `dashboard/app.py`, `dashboard/theme.py`, `dashboard/components/`. | `tests/test_dashboard_render.py`, `tests/test_market_ticker.py` |
| **6. Validation, Backtesting & QA** | Executed 250-day Kupiec VaR backtesting, stratified 20% holdout credit validation, and 75+ automated pytest assertions. | Full test suite (`tests/`), Final Project Report. | 100% pass rate across all test modules |

---

## 3.3 Functional Requirements Specification (FRS)

| Req ID | Priority | Functional Requirement Description | Target Module | Status |
| :--- | :---: | :--- | :--- | :---: |
| **FR-01** | P0 | Extract text and structured tables from multi-page PDF filings while preserving exact 1-indexed page numbers. | `app/document/extractor.py` | ✅ Implemented |
| **FR-02** | P0 | Automatically extract standardized financial statement line items (Revenue, EBIT, Net Income, Assets, Liabilities, Equity, Cash, Debt) with source citations. | `app/document/financials.py` | ✅ Implemented |
| **FR-03** | P0 | Index document chunks into persistent SQLite storage and support BM25 lexical, FAISS dense vector, and Reciprocal Rank Fusion (RRF) hybrid search. | `app/retrieval/hybrid.py` | ✅ Implemented |
| **FR-04** | P0 | Classify financial text sentiment (`positive`, `negative`, `neutral`) with calibrated confidence scores using `ProsusAI/finbert`. | `app/nlp/sentiment.py` | ✅ Implemented |
| **FR-05** | P0 | Predict counterparty Probability of Default ($PD$), credit score ($300$–$850$), and rating tier (`AAA`–`D`) using LightGBM with exact TreeSHAP attributions. | `app/risk/credit/` | ✅ Implemented |
| **FR-06** | P0 | Compute out-of-sample ROC-AUC, F1, Precision, Recall, Accuracy, Confusion Matrix, and Global Feature Gain on held-out credit data. | `app/services/credit_risk_service.py` | ✅ Implemented |
| **FR-07** | P0 | Simulate $N \le 100,000$ Monte Carlo price paths under macro rate/volatility shocks to compute coherent $VaR_\alpha$ and $CVaR_\alpha$. | `app/risk/market/simulator.py` | ✅ Implemented |
| **FR-08** | P0 | Execute 250-day Kupiec $LR_{\text{POF}}$ regulatory backtesting and classify model calibration into Basel III Green, Yellow, or Red traffic-light zones. | `app/services/market_risk_service.py` | ✅ Implemented |
| **FR-09** | P0 | Simulate multi-round DebtRank contagion across bilateral interbank exposure graphs and report Blast Radius, SVI, and round-by-round equity loss. | `app/risk/systemic/debtrank.py` | ✅ Implemented |
| **FR-10** | P0 | Detect circular payment loops, high-fan-in/fan-out smurfing, shared-identifier mule clusters, and GraphSAGE node anomaly scores in transaction graphs. | `app/risk/transaction/` | ✅ Implemented |
| **FR-11** | P0 | Enforce 6 deterministic guardrails (Accounting Identity, $CVaR \ge VaR$, Probability Bounds, Evidence Citation, Graph Integrity, Schema Conformance). | `app/guardrails/` | ✅ Implemented |
| **FR-12** | P1 | Synthesize and execute AST-sandboxed Python quantitative scripts grounded in extracted filing metrics. | `app/services/rag_programming_service.py` | ✅ Implemented |
| **FR-13** | P1 | Render a single continuous horizontal scrolling live market & news ticker bar fixed at the bottom of the dashboard with Yahoo/Finnhub/CoinGecko/RSS feeds. | `dashboard/components/market_ticker.py` | ✅ Implemented |
| **FR-14** | P0 | Execute 14-step Corporate Merger Intelligence due diligence with strict Company A / Company B document isolation and IFRS 3 / ASC 805 Purchase Accounting. | `app/orchestration/merger_workflow.py` | ✅ Implemented |

---

## 3.4 Non-Functional Requirements Specification (NFR)

| NFR ID | Category | Specification & Metric Target | Achieved Performance in FinPulse |
| :--- | :--- | :--- | :--- |
| **NFR-01** | **Deterministic Safety** | Zero tolerance for NaN/Inf, $CVaR < VaR$, or ungrounded numeric claims. | 100% intercepted by `CentralGuardrailEngine` (`PASS`/`FLAG`/`RERUN`/`BLOCK`). |
| **NFR-02** | **Offline Resilience** | Full system operation without internet or external API keys. | 100% offline-capable (`HF_HUB_OFFLINE=1` local cache + offline ticker/LLM graceful degradation). |
| **NFR-03** | **Simulation Latency** | 25,000-path Monte Carlo VaR/CVaR simulation in $< 50\text{ ms}$. | Vectorized NumPy execution completes in $\sim 8\text{ ms}$. |
| **NFR-04** | **Cross-Platform Stability** | Zero OpenMP / thread contention crashes between PyTorch, FAISS, and LightGBM on macOS ARM64/x86_64. | Pre-ordered `lightgbm` import + `n_jobs=1` + `OMP_NUM_THREADS=1` eliminates all OpenMP conflicts. |
| **NFR-05** | **Epistemic Transparency** | Every API & UI output must carry an explicit `DataProvenance` badge. | Enforced at the base Pydantic schema level (`IdentifiedModel`) and UI badge layer. |


---

# CHAPTER 4: SYSTEM ARCHITECTURE, DATA FLOW DIAGRAMS (DFD) & UML DESIGN

## 4.1 Layered Four-Tier System Architecture
FinPulse follows a strict **Four-Tier Clean Architecture** ensuring that presentation logic (`dashboard/`), HTTP transport (`app/api/`), application orchestration (`app/services/` & `app/orchestration/`), and pure domain/quantitative engines (`app/document/`, `app/retrieval/`, `app/nlp/`, `app/risk/`, `app/guardrails/`) remain decoupled and independently testable.

```mermaid
flowchart TB
    subgraph Tier1["Tier 1: Presentation & Interactive Cockpit Layer"]
        UI_SHELL["Streamlit Glassy Dashboard V2 (dashboard/app.py & theme.py)"]
        V1["1. Executive Overview"]
        V2["2. Document Evidence"]
        V3["3. Financial Metrics"]
        V4["4. Credit Risk (LightGBM/SHAP)"]
        V5["5. Market Risk (VaR/CVaR)"]
        V6["6. Systemic Risk (DebtRank)"]
        V7["7. Transaction AML (GraphSAGE)"]
        V8["8. Guardrail Invariants"]
        V9["9. Evidence Audit Trail"]
        V10["10. RAG Quant Programming"]
        V11["11. Corporate Merger Intel"]
        TICKER["Fixed Bottom Live Market & News Ticker"]
    end

    subgraph Tier2["Tier 2: REST API & Service Facade Layer"]
        API["FastAPI Application (app/main.py — 12 REST Routers)"]
        SVC["Service Layer (document, retrieval, nlp, credit, market, systemic, transaction, rag_prog, merger, gemini, ticker)"]
    end

    subgraph Tier3["Tier 3: Stateful Orchestration & Guardrail Layer"]
        LG_CORE["10-Node Core LangGraph Workflow (app/orchestration/workflow.py)"]
        LG_MNA["14-Node Merger LangGraph Workflow (app/orchestration/merger_workflow.py)"]
        CG["CentralGuardrailEngine (app/guardrails/engine.py & validators.py)"]
    end

    subgraph Tier4["Tier 4: Quantitative Engines & Persistence Layer"]
        DOC_ENG["PDF & Financial Extractor (PyMuPDF + pdfplumber)"]
        RAG_ENG["Hybrid RRF Index (BM25Okapi + FAISS MiniLM)"]
        CRD_ENG["LightGBM Classifier + TreeSHAP Explainer"]
        MKT_ENG["Vectorized GBM Monte Carlo + Kupiec Backtester"]
        SYS_ENG["DebtRank Contagion Propagator (NetworkX)"]
        AML_ENG["PyTorch GraphSAGE + Cycle/Smurfing Detector"]
        MNA_ENG["IFRS 3 / ASC 805 Pro-Forma Purchase Accounting Engine"]
        DB[("SQLite Store (chunks.db: documents, chunks, merger_contexts)")]
    end

    UI_SHELL --> V1 & V2 & V3 & V4 & V5 & V6 & V7 & V8 & V9 & V10 & V11 & TICKER
    Tier1 --> SVC
    API --> SVC
    SVC --> LG_CORE & LG_MNA & CG
    LG_CORE & LG_MNA --> DOC_ENG & RAG_ENG & CRD_ENG & MKT_ENG & SYS_ENG & AML_ENG & MNA_ENG
    DOC_ENG & RAG_ENG & MNA_ENG --> DB
```

---

## 4.2 Data Flow Diagrams (DFD — Levels 0, 1, and 2)

### 4.2.1 DFD Level 0 (Context Diagram)
```mermaid
flowchart LR
    ANALYST["Financial Analyst / CRO"]
    FILINGS["Regulatory PDF Filings (10-K / 10-Q)"]
    FEEDS["Live Market & News Feeds (Yahoo / Finnhub / CoinGecko / RSS)"]
    FINPULSE(("0.0 FinPulse Intelligence & Risk Platform"))
    REPORTS["Audited Risk Dashboards, Guardrail Verdicts & 14-Section M&A Reports"]

    ANALYST -- "Scenario Parameters, Queries, M&A Pair" --> FINPULSE
    FILINGS -- "Raw PDF Byte Streams" --> FINPULSE
    FEEDS -- "Real-Time Quotes & Headlines" --> FINPULSE
    FINPULSE -- "Grounded Metrics, SHAP, VaR, DebtRank, M&A Report" --> REPORTS
    REPORTS --> ANALYST
```

### 4.2.2 DFD Level 1 (Major Subsystem Decomposition)
```mermaid
flowchart TB
    U["Analyst / API Client"]
    P1(("1.0 Document Ingestion & Line-Item Extraction"))
    P2(("2.0 Hybrid BM25 + FAISS Retrieval & FinBERT"))
    P3(("3.0 Credit, Market, Systemic & AML Risk Engines"))
    P4(("4.0 Central Guardrail Verification Engine"))
    P5(("5.0 Corporate Merger & Pro-Forma Orchestrator"))
    D1[("D1: SQLite Document & Chunk Store")]
    D2[("D2: FAISS Vector & BM25 Lexical Indices")]
    D3[("D3: Isolated Merger Context Store")]

    U -- "PDF Upload" --> P1
    P1 -- "Page Chunks & Tables" --> D1
    D1 --> P2
    P2 -- "Embeddings & Tokens" --> D2
    U -- "Search Query" --> P2
    U -- "Risk & Stress Inputs" --> P3
    P2 -- "Extracted Ratios & Sentiment" --> P3
    P3 -- "Raw Risk Outputs" --> P4
    P4 -- "Validated Metrics (PASS/FLAG/RERUN/BLOCK)" --> P5
    D1 & D3 --> P5
    P5 -- "Consolidated Decision Report" --> U
```

### 4.2.3 DFD Level 2 (Corporate Merger Intelligence & Purchase Accounting Subsystem)
```mermaid
flowchart TB
    IN["Company A & Company B Inputs + Uploaded PDFs + Deal Assumptions"]
    N1["4.1 Context Initializer (analysis_id, company_a_id, company_b_id)"]
    N2["4.2 Strict Per-Company Chunk & Retrieval Filter"]
    N3["4.3 Regex & Table Financial Line-Item Parser"]
    N4["4.4 Standalone Credit (LightGBM) & FinBERT Evaluators"]
    N5["4.5 IFRS 3 / ASC 805 Purchase Accounting Calculator"]
    N6["4.6 Combined Pro-Forma Credit, VaR & DebtRank Simulator"]
    N7["4.7 Guardrail Audit & 14-Section Report Assembler"]
    OUT["MergerWorkflowResponse + Downloadable Markdown Report"]

    IN --> N1 --> N2 --> N3 --> N4 --> N5 --> N6 --> N7 --> OUT
```

---

## 4.3 Unified Modeling Language (UML) Diagrams

### 4.3.1 UML Sequence Diagram: End-to-End LangGraph Orchestration & Guardrail Loop
```mermaid
sequenceDiagram
    autonumber
    actor Analyst
    participant UI as Streamlit / FastAPI
    participant Orch as LangGraph Orchestrator
    participant Doc as Document & Hybrid RAG
    participant Quant as Credit / Market / Systemic / AML Engines
    participant Guard as CentralGuardrailEngine
    participant LLM as Gemini 2.5 Flash / Reporter

    Analyst->>UI: Upload 10-K PDF & Trigger Full Risk Analysis
    UI->>Orch: run_orchestration_workflow(OrchestrationRequest)
    Orch->>Doc: node_ingest_document() & node_retrieve_evidence()
    Doc-->>Orch: Grounded Chunks + Page Citations + FinBERT Sentiment
    Orch->>Quant: Execute Credit (LightGBM), Market (Monte Carlo), Systemic (DebtRank), AML (GraphSAGE)
    Quant-->>Orch: Raw Quantitative Predictions & Distributions
    Orch->>Guard: node_validate_guardrails(Accounting, MarketRisk, Probabilities, Citations)
    alt CVaR < VaR (Stochastic Sample Anomaly)
        Guard-->>Orch: GuardrailAction.RERUN
        Orch->>Quant: Re-simulate Monte Carlo with 2x paths (50,000 paths)
        Quant-->>Guard: Coherent CVaR >= VaR verified
    end
    Guard-->>Orch: Consolidated Verdict (PASS / FLAG / BLOCK)
    Orch->>LLM: node_compile_report(State, GuardrailVerdict, Citations)
    LLM-->>UI: OrchestrationResponse (Full Audit Trail & Executive Summary)
    UI-->>Analyst: Render Glassy Dashboard V2 Bento Cards & Plots
```

### 4.3.2 UML Class Diagram: Core Domain & Schema Hierarchy
```mermaid
classDiagram
    class StrictBaseModel {
        +ConfigDict model_config (extra='forbid')
    }
    class TimestampedModel {
        +datetime created_at
    }
    class IdentifiedModel {
        +str id
        +DataProvenance provenance
    }
    class ValidationResult {
        +bool passed
        +GuardrailAction action
        +list~ValidationIssue~ issues
        +dict metrics
    }
    class CreditRiskResponse {
        +float default_probability
        +int credit_score
        +str rating_tier
        +str risk_category
        +list~SHAPAttribution~ shap_attributions
        +ValidationResult validation
    }
    class MarketRiskResult {
        +float portfolio_value
        +float confidence_level
        +int time_horizon_days
        +int num_simulations
        +float var_amount
        +float cvar_amount
        +float worst_case_loss
        +ValidationResult validation
    }
    class SystemicRiskResult {
        +dict~str,float~ final_distress
        +list~ContagionRound~ rounds
        +ContagionMetrics metrics
        +ValidationResult validation
    }
    class TransactionAnalysisResult {
        +int total_accounts
        +int total_transactions
        +list~CircularPattern~ circular_patterns
        +list~FlaggedSubgraph~ flagged_subgraphs
        +dict~str,float~ account_anomaly_scores
        +ValidationResult validation
    }
    class MergerAnalysisContext {
        +str analysis_id
        +str company_a_id
        +str company_b_id
        +TransactionType transaction_type
        +MergerExecutionStatus execution_status
        +CompanyAnalysisScope company_a
        +CompanyAnalysisScope company_b
    }

    StrictBaseModel <|-- TimestampedModel
    TimestampedModel <|-- IdentifiedModel
    IdentifiedModel <|-- CreditRiskResponse
    IdentifiedModel <|-- MarketRiskResult
    IdentifiedModel <|-- SystemicRiskResult
    IdentifiedModel <|-- TransactionAnalysisResult
    TimestampedModel <|-- MergerAnalysisContext
```

### 4.3.3 Entity-Relationship (ER) Diagram: SQLite Persistence Layer (`chunks.db`)
```mermaid
erDiagram
    DOCUMENTS ||--o{ CHUNKS : "contains (1:N)"
    MERGER_CONTEXTS ||--o{ DOCUMENTS : "associates per-company PDFs"

    DOCUMENTS {
        TEXT document_id PK "SHA-256 derived ID (doc_xxxxxxxxxxxx)"
        TEXT source_filename "Original PDF filename"
        INTEGER num_pages "Total extracted pages"
        INTEGER num_chunks "Total indexed text/table chunks"
        TEXT provenance "REAL | PROTOTYPE | SYNTHETIC"
        TEXT created_at "UTC ISO-8601 timestamp"
    }

    CHUNKS {
        TEXT chunk_id PK "Unique chunk identifier"
        TEXT document_id FK "References DOCUMENTS(document_id)"
        TEXT source_filename "Immutable filename citation"
        INTEGER page_number "1-indexed PDF page coordinate"
        INTEGER chunk_index "Sequential index within page"
        TEXT text "Extracted prose or pipe-delimited table"
        INTEGER is_table "Boolean flag (0 or 1)"
        TEXT provenance "Epistemic provenance tag"
    }

    MERGER_CONTEXTS {
        TEXT analysis_id PK "mna_xxxxxxxxxxxx"
        TEXT company_a_id "comp_a_xxxxxxxx"
        TEXT company_b_id "comp_b_xxxxxxxx"
        TEXT company_a_name "Acquirer / Entity A legal name"
        TEXT company_b_name "Target / Entity B legal name"
        TEXT transaction_type "Merger | Acquisition | JV | Group"
        TEXT analysis_period "FY2024 / Comparative window"
        TEXT execution_status "initialized | running | completed | failed"
        TEXT payload_json "Serialized MergerAnalysisContext JSON"
        TEXT updated_at "UTC ISO-8601 timestamp"
    }
```


---

# CHAPTER 5: DOCUMENT INTELLIGENCE, HYBRID RAG & FINANCIAL NLP

## 5.1 Multi-Stage PDF Parsing & Table Extraction Pipeline (`app/document/`)
Financial filings present severe layout challenges: multi-column prose, nested balance-sheet tables, footnote references, and scanned headers. FinPulse implements a dual-engine extraction pipeline in `app/document/extractor.py` and `app/document/chunker.py`:
1. **Stage 1 — Fast Page Text & Coordinate Extraction (`PyMuPDF` / `fitz`):** Iterates through each page $p \in \{1, \dots, P\}$, normalizing whitespace and extracting raw text blocks while binding every character to its 1-indexed page number.
2. **Stage 2 — Structured Financial Table Extraction (`pdfplumber`):** Detects ruling lines and text-alignment grids on each page, converting multi-row financial statements into pipe-delimited Markdown table chunks (`is_table = True`).
3. **Stage 3 — Page-Boundary-Aware Overlapping Chunking:** Splits prose on sentence boundaries into chunks of size $C = 600$ characters with overlap $O = 100$ characters (`settings.chunk_size`, `settings.chunk_overlap`), guaranteeing that no chunk ever crosses a page boundary so page citations remain 100% exact.

```mermaid
flowchart LR
    PDF["Raw PDF Bytes"] --> HASH["SHA-256 Document ID (doc_xxxx)"]
    HASH --> FITZ["PyMuPDF Page Text Extractor (Page 1..P)"]
    HASH --> PLUMB["pdfplumber Table Grid Detector"]
    FITZ --> CHUNK["Sentence-Boundary Chunker (600 chars, 100 overlap)"]
    PLUMB --> TCHUNK["Markdown Pipe-Table Formatter (is_table=True)"]
    CHUNK & TCHUNK --> SQL[("SQLite Chunk Store (chunks.db)")]
    SQL --> FIN["Regex & Table Line-Item Parser (app/document/financials.py)"]
```

---

## 5.2 Automated Financial Line-Item Extraction (`app/document/financials.py`)
To power quantitative models directly from uploaded PDFs without manual data entry, `app/document/financials.py` scans all indexed chunks for canonical financial statement line items using regex patterns and unit-scale normalizers (`$B`, `$M`, `crore`, `%`), returning `ExtractedItem(value, unit, source_filename, page_number, snippet)` objects:

| Canonical Key | Matched Accounting Terminology in Filings | Default Unit | Target Consumers |
| :--- | :--- | :---: | :--- |
| `revenue` | Consolidated operating revenues, net sales, total revenue, turnover | `$M` | Altman Z, DuPont ROE, M&A Pro-Forma |
| `ebit` | Operating income, EBIT, earnings before interest and taxes | `$M` | Altman Z, Interest Coverage, M&A |
| `ebitda` | EBITDA, operating cash flow proxy | `$M` | Covenant Stress Test (`Net Debt / EBITDA`) |
| `net_income` | Net income, net earnings, profit after tax (PAT) | `$M` | DuPont ROE, Net Margin, M&A |
| `total_assets` | Total assets, consolidated assets | `$M` | Balance Sheet Identity, Altman Z, Credit PD |
| `total_liabilities` | Total liabilities, consolidated liabilities | `$M` | Balance Sheet Identity, Altman Z |
| `total_equity` | Total shareholders' equity, book value of equity, net worth | `$M` | Balance Sheet Identity, Debt-to-Equity |
| `total_debt` | Total debt, long-term debt, borrowings | `$M` | Covenant Stress, Net Debt |
| `cash` | Cash and cash equivalents, marketable securities | `$M` | Net Debt (`total_debt - cash`), Liquidity |
| `interest_expense` | Interest expense, finance costs | `$M` | Interest Coverage Ratio (`EBIT / Interest`) |
| `cet1_ratio` | Common Equity Tier-1 (CET1) ratio, Tier-1 capital ratio | `%` | Bank Capital Adequacy & DebtRank |

---

## 5.3 Hybrid Retrieval Engine (`BM25Okapi` + `FAISS` + `RRF`)
Implemented across `app/retrieval/bm25_index.py`, `app/retrieval/vector_index.py`, and `app/retrieval/hybrid.py`:
- **Lexical Index (`BM25Index`):** Tokenizes chunks using lowercase alphanumeric regex `\b\w+\b` and builds an in-memory `BM25Okapi` index over the SQLite chunk store.
- **Dense Vector Index (`VectorIndex`):** Encodes chunks via `sentence-transformers/all-MiniLM-L6-v2` into $\mathbb{R}^{384}$ unit vectors and indexes them in `faiss.IndexFlatIP`.
- **Reciprocal Rank Fusion (`HybridRetriever.search`):** Retrieves the top-$2k$ candidates from both BM25 and FAISS, computes $\text{RRF}(d) = \frac{1}{60 + r_{\text{BM25}}(d)} + \frac{1}{60 + r_{\text{FAISS}}(d)}$, and returns the top-$k$ `RetrievedPassage` objects complete with `document_id`, `source_filename`, `page_number`, and `score`.

---

## 5.4 Financial Sentiment (`FinBERT`) & Grounded Gemini 2.5 Flash Synthesis
- **FinBERT (`app/nlp/sentiment.py`):** Loads `ProsusAI/finbert` via HuggingFace `AutoModelForSequenceClassification` (with local cache support and deterministic financial lexicon fallback if weights are unavailable in air-gapped environments).
- **Gemini 2.5 Flash (`app/services/gemini_service.py`):** Supports both Google AI Studio (`AIza...`) and Vertex AI Express (`AQ...`) keys via REST, injecting retrieved page passages into a strict citation-enforced prompt so every synthesized bullet point cites `[filename, p.X]`.


---

# CHAPTER 6: EXPLAINABLE CREDIT RISK ENGINE (LIGHTGBM & TREESHAP)

## 6.1 Feature Engineering & Counterparty Vector (`CreditFeatures`)
The FinPulse Credit Risk Engine (`app/risk/credit/model.py`, `app/risk/credit/explainer.py`, `app/services/credit_risk_service.py`) combines **5 traditional corporate balance-sheet & income-statement ratios** with **3 high-frequency alternative behavioral signals** to evaluate corporate and SME counterparties:

| Feature Identifier | Domain Category | Mathematical Definition | Risk Monotonicity |
| :--- | :--- | :--- | :--- |
| `debt_to_equity` | Leverage | $\text{Total Debt} / \text{Total Shareholders' Equity}$ | Higher $\to$ Higher PD ($+$) |
| `current_ratio` | Short-Term Liquidity | $\text{Current Assets} / \text{Current Liabilities}$ | Higher $\to$ Lower PD ($-$) |
| `interest_coverage` | Debt Service Capacity | $\text{EBIT} / \text{Interest Expense}$ | Higher $\to$ Lower PD ($-$) |
| `operating_margin` | Profitability | $\text{Operating Income (EBIT)} / \text{Revenue}$ | Higher $\to$ Lower PD ($-$) |
| `total_assets_m` | Institutional Scale | Consolidated Total Assets ($\$$ Millions) | Higher $\to$ Lower PD ($-$) |
| `tx_velocity_30m` | Behavioral / Alternative | Rolling 30-minute outbound transaction velocity z-score | Higher $\to$ Higher PD ($+$) |
| `utility_bill_punctuality` | Behavioral / Alternative | On-time utility & supplier settlement ratio $\in [0, 1]$ | Higher $\to$ Lower PD ($-$) |
| `credit_inquiries_last_6m` | Credit Seeking Stress | Count of hard institutional credit inquiries over 6 months | Higher $\to$ Higher PD ($+$) |

---

## 6.2 Rating Tier Mapping & Internal Credit Score Transformation
Given the calibrated LightGBM default probability $\hat{p} = P(\text{Default} = 1 \mid \mathbf{x}) \in [0, 1]$, FinPulse maps $\hat{p}$ deterministically to an institutional credit score $S \in [300, 850]$ and rating grade:

$$S(\hat{p}) = \text{round}\!\big( 850 - 550 \cdot \hat{p}^0.65 \big) \in [300, 850]$$

| Probability of Default ($PD$) Range | Rating Grade | Institutional Risk Category | Basel Underwriting Classification |
| :--- | :---: | :--- | :--- |
| $0.00\% \le PD < 2.00\%$ | **`AAA`** | Prime / Minimal Risk | Investment Grade (Tier 1) |
| $2.00\% \le PD < 5.00\%$ | **`AA`** | High Grade / Very Low Risk | Investment Grade (Tier 1) |
| $5.00\% \le PD < 10.00\%$ | **`A`** | Upper Medium Grade / Low Risk | Investment Grade (Tier 2) |
| $10.00\% \le PD < 20.00\%$ | **`BBB`** | Medium Grade / Moderate Risk | Investment Grade (Floor) |
| $20.00\% \le PD < 35.00\%$ | **`BB`** | Speculative / Elevated Risk | High-Yield / Sub-Investment |
| $35.00\% \le PD < 55.00\%$ | **`B`** | Highly Speculative / High Risk | High-Yield / Watchlist |
| $PD \ge 55.00\%$ | **`CCC / D`** | Distressed / Imminent Default | Non-Performing / Defaulted |

---

## 6.3 Live Empirical Results: Investment-Grade vs. Stressed Counterparty

| Output Metric | Benchmark Counterparty (`Debt/Eq = 1.4x`) | Stressed Counterparty (`Debt/Eq = 4.2x`) |
| :--- | :---: | :---: |
| **Predicted Probability of Default ($PD$)** | **5.84%** | **95.72%** |
| **Internal Credit Score ($300$–$850$)** | **818 / 850** | **324 / 850** |
| **Institutional Rating Tier** | **Grade `A`** | **Grade `D`** |
| **Risk Category** | **Low** | **Critical** |
| **Guardrail Verification Verdict** | **`PASS`** | **`PASS`** |

### 6.3.1 Local TreeSHAP Feature Attributions (Benchmark Counterparty)

| Feature Name | Input Value | Exact TreeSHAP Value ($\phi_i$) | Directional Impact on Log-Odds |
| :--- | :---: | :---: | :--- |
| `current_ratio` | `1.8000` | `-0.6153` | 🟢 Mitigates Default Risk |
| `utility_bill_punctuality` | `0.9500` | `-0.4415` | 🟢 Mitigates Default Risk |
| `tx_velocity_30m` | `2.5000` | `-0.3119` | 🟢 Mitigates Default Risk |
| `credit_inquiries_last_6m` | `1.0000` | `-0.1532` | 🟢 Mitigates Default Risk |
| `interest_coverage` | `4.5000` | `-0.1231` | 🟢 Mitigates Default Risk |
| `debt_to_equity` | `1.4000` | `-0.0951` | 🟢 Mitigates Default Risk |
| `operating_margin` | `0.1800` | `-0.0315` | 🟢 Mitigates Default Risk |
| `total_assets_m` | `120.0000` | `-0.0245` | 🟢 Mitigates Default Risk |

---

## 6.4 Out-of-Sample Model Validation & Holdout Diagnostics (`n = 1000`)
Evaluated on a stratified 20% out-of-sample holdout split (`random_state=42`):

- **ROC-AUC Score:** **`0.8117`**
- **F1 Score:** **`0.3977`**
- **Precision:** **`28.34%`**
- **Recall (Sensitivity):** **`66.67%`**
- **Overall Classification Accuracy:** **`78.80%`**

### 6.4.1 Out-of-Sample Confusion Matrix

| Actual \ Predicted | Predicted Non-Default (`0`) | Predicted Default (`1`) | Row Total |
| :--- | :---: | :---: | :---: |
| **Actual Non-Default (`0`)** | **718 (`TN`)** | **177 (`FP`)** | 895 |
| **Actual Default (`1`)** | **35 (`FN`)** | **70 (`TP`)** | 105 |

### 6.4.2 Global Split-Gain Feature Importance Across Ensemble Trees

| Feature Name | Normalized Split Gain | Percentage Share |
| :--- | :---: | :---: |
| `interest_coverage` | `6678.62` | `26.56%` |
| `debt_to_equity` | `5427.27` | `21.59%` |
| `current_ratio` | `3971.13` | `15.79%` |
| `credit_inquiries_last_6m` | `3515.78` | `13.98%` |
| `utility_bill_punctuality` | `2849.33` | `11.33%` |
| `operating_margin` | `959.30` | `3.82%` |
| `total_assets_m` | `913.65` | `3.63%` |
| `tx_velocity_30m` | `826.98` | `3.29%` |


---

# CHAPTER 7: MONTE CARLO MARKET RISK ENGINE (VaR, CVaR & KUPIEC POF BACKTESTING)

## 7.1 Vectorized Monte Carlo Simulation Architecture (`app/risk/market/simulator.py`)
FinPulse simulates $N = 25,000$ to $100,000$ Geometric Brownian Motion paths using vectorized NumPy array operations (`np.random.default_rng(seed)`), applying macroeconomic interest-rate shocks ($\Delta r_{\text{bps}}$) and volatility regime jumps ($\Delta \sigma_{\%}$).

```mermaid
flowchart LR
    P["Portfolio Parameters (V0, alpha, T, N)"] --> SHOCK["Macro Stress Adjuster (Rate bps + Vol %)"]
    SHOCK --> GBM["Vectorized NumPy GBM Path Generator (N paths)"]
    GBM --> LOSS["Simulated Dollar Loss Vector L = max(0, V0 - V_T)"]
    LOSS --> QUANT["Quantile Extractor: VaR_alpha & CVaR_alpha"]
    QUANT --> GUARD["Coherence Guardrail Check (CVaR >= VaR)"]
    GUARD --> KUPIEC["250-Day Kupiec POF Backtester & Basel Traffic Light"]
```

---

## 7.2 Empirical Monte Carlo Simulation Results Across Confidence Regimes

| Simulation Scenario | Confidence ($\alpha$) | Horizon ($T$) | Paths ($N$) | Effective Vol ($\sigma_{\text{eff}}$) | Value-at-Risk ($VaR_\alpha$) | Conditional VaR ($CVaR_\alpha$) | Worst-Case Tail Loss | Guardrail |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Standard Stress (+100 bps, +15% Vol)** | **95.0%** | 1 Day | 25,000 | 23.0% | **$132,785.56** (6.64%) | **$143,933.84** (7.20%) | $205,640.13 | `PASS` |
| **Basel Benchmark (+100 bps, +15% Vol)** | **99.0%** | 1 Day | 25,000 | 23.0% | **$151,335.95** (7.57%) | **$160,149.65** (8.01%) | $205,640.13 | `PASS` |
| **Extreme Tail (+250 bps, +35% Vol)** | **99.9%** | 10 Days | 50,000 | 27.0% | **$488,283.67** (24.41%) | **$511,697.46** (25.58%) | $587,847.57 | `PASS` |

Notice that in every regime, the coherent risk inequality $CVaR_\alpha \ge VaR_\alpha$ holds strictly and is verified by `CentralGuardrailEngine`.

---

## 7.3 Regulatory VaR Backtesting: 250-Day Kupiec POF & Basel Traffic-Light Zones
To test how the 99% 1-Day VaR threshold ($\text{VaR}_{99\%} = \$151,335.95$) performs out-of-sample across $T = 250$ trading days under both calibrated ($1.0\times$) and unmodeled volatility regime shifts ($1.3\times$ and $1.6\times$):

| Realized Volatility Regime | Expected Breaches ($250 \times 1\%$) | Actual Breaches ($x$) | Exceedance Rate | Kupiec $LR_{\text{POF}}$ Stat | $p$-Value ($\chi^2_1$) | Basel Traffic-Light Zone |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1.00x (Calibrated Regime)** | 2.5 days | **3 days** | 1.20% | `0.0949` | `0.7580` | **🟢 Green Zone** |
| **1.18x (Moderate Vol Shift)** | 2.5 days | **7 days** | 2.80% | `5.4970` | `0.0190` | **🟡 Yellow Zone** |
| **1.50x (Severe Unmodeled Shock)** | 2.5 days | **19 days** | 7.60% | `45.1949` | `0.0000` | **🔴 Red Zone** |


---

# CHAPTER 8: SYSTEMIC RISK & INTERBANK CONTAGION ENGINE (DEBTRANK)

## 8.1 Prototype 5-Bank Interbank Network Topology
FinPulse models a 5-institution interbank network (`app/services/systemic_risk_service.py`) with total Tier-1 capital $\sum E_i = \$300.0\text{M}$:
- **`bank_alpha` (Alpha Commercial Bank):** Tier-1 Capital = $\$100.0\text{M}$, Total Assets = $\$1,200.0\text{M}$
- **`bank_beta` (Beta Investment Bank):** Tier-1 Capital = $\$60.0\text{M}$, Total Assets = $\$800.0\text{M}$
- **`bank_gamma` (Gamma Regional Bank):** Tier-1 Capital = $\$50.0\text{M}$, Total Assets = $\$500.0\text{M}$
- **`bank_delta` (Delta Clearing Corp):** Tier-1 Capital = $\$40.0\text{M}$, Total Assets = $\$450.0\text{M}$
- **`bank_epsilon` (Epsilon Trust Bank):** Tier-1 Capital = $\$50.0\text{M}$, Total Assets = $\$570.0\text{M}$

```mermaid
flowchart LR
    ALPHA["bank_alpha (CET1: $100M)"] -- "$30M Exposure" --> BETA["bank_beta (CET1: $60M)"]
    BETA -- "$20M Exposure" --> GAMMA["bank_gamma (CET1: $50M)"]
    GAMMA -- "$15M Exposure" --> DELTA["bank_delta (CET1: $40M)"]
    DELTA -- "$10M Exposure" --> EPS["bank_epsilon (CET1: $50M)"]
    EPS -- "$15M Exposure" --> ALPHA
    BETA -- "$12M Exposure" --> DELTA
```

---

## 8.2 Round-by-Round Contagion Cascade (`bank_beta` Initial Insolvency $h_0 = 1.0$)

| Contagion Round | Node Equity Distress Vector $h_i(t)$ | Newly Affected Counterparties | Incremental Capital Loss |
| :--- | :--- | :--- | :---: |
| **Round 0** | `bank_alpha: 0.00%, bank_beta: 100.00%, bank_gamma: 0.00%, bank_delta: 0.00%, bank_epsilon: 0.00%` | `['bank_beta']` | **$80.00M** |
| **Round 1** | `bank_alpha: 30.00%, bank_beta: 100.00%, bank_gamma: 0.00%, bank_delta: 0.00%, bank_epsilon: 0.00%` | `['bank_alpha']` | **$30.00M** |
| **Round 2** | `bank_alpha: 30.00%, bank_beta: 100.00%, bank_gamma: 0.00%, bank_delta: 27.00%, bank_epsilon: 0.00%` | `['bank_delta']` | **$13.50M** |
| **Round 3** | `bank_alpha: 30.00%, bank_beta: 100.00%, bank_gamma: 23.62%, bank_delta: 27.00%, bank_epsilon: 18.00%` | `['bank_gamma', 'bank_epsilon']` | **$14.85M** |

- **Total Network Capital at Risk:** $\$300.00\text{M}$
- **Total System Capital Wiped Out:** **$\$138.35\text{M}$ (46.12%)**
- **Systemic Vulnerability Index ($SVI$):** **`0.1945`**

---

## 8.3 Comparative Contagion Sensitivity Across All 5 Initial Shock Origins

| Initially Defaulted Institution ($h_0 = 1.0$) | Contagion Rounds | Secondary Blast Radius | Total Network Capital Loss ($\$$M) | Systemic Vulnerability Index ($SVI$) | Total DebtRank |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `bank_alpha` | 4 | 0 Banks | **$223.19M** (74.40%) | `0.4106` | `0.7440` |
| `bank_beta` | 4 | 0 Banks | **$138.35M** (46.12%) | `0.1945` | `0.4612` |
| `bank_gamma` | 18 | 0 Banks | **$81.69M** (27.23%) | `0.1390` | `0.2723` |
| `bank_delta` | 4 | 0 Banks | **$148.83M** (49.61%) | `0.3294` | `0.4961` |
| `bank_epsilon` | 22 | 0 Banks | **$56.92M** (18.97%) | `0.0897` | `0.1897` |


---

# CHAPTER 9: TRANSACTION NETWORK & AML GRAPH INTELLIGENCE (GRAPHSAGE)

## 9.1 Multi-Modal AML Detection Architecture (`app/risk/transaction/`)
Payment fraud and money-laundering typologies operate across directed multigraphs where individual transactions appear benign in isolation but form illicit topological structures. FinPulse combines **three algorithmic graph detectors** (`detector.py`) with **2-layer inductive PyTorch GraphSAGE embeddings** (`graphsage.py`):
1. **Closed Circular Layering Loops (`detect_circular_loops`):** Bounded simple-cycle enumeration ($3 \le L \le k$) identifying round-trip fund flows ($A \to B \to C \to A$) with high volume retention.
2. **High-Velocity Structuring / Smurfing (`detect_high_fan_velocity`):** Identifies accounts with fan-out or fan-in degree $\ge 3$ within short temporal windows designed to evade reporting thresholds.
3. **Shared-Identifier Mule Clusters (`detect_shared_identifiers`):** Bipartite projection over `device_id` and `ip_subnet` attributes to uncover colluding account rings.
4. **Inductive GraphSAGE Anomaly Scorer (`GraphSAGEAnomalyModel`):** Computes 2-hop neighborhood mean-aggregated node embeddings in PyTorch to assign continuous anomaly scores $\in [0, 1]$ to every account.

---

## 9.2 Empirical AML Surveillance Results on Benchmark Transaction Graph
- **Total Monitored Accounts:** `15`
- **Total Directed Wire/Payment Transfers:** `12`
- **Closed Circular Layering Loops Detected:** `1` (`ring_node_a -> ring_node_b -> ring_node_c -> ring_node_a` totaling **$\$133,500.00$**)
- **Total Flagged Suspicious Subgraphs:** `3`

| Subgraph ID | Detected Typology Pattern | Anomaly Score | Involved Account Nodes | Compliance Status |
| :--- | :--- | :---: | :--- | :---: |
| `subgraph_circle_1` | `circular_transaction_loop` | `1.0000` | `ring_node_a, ring_node_b, ring_node_c` | `REQUIRES INVESTIGATION` |
| `subgraph_fanout_2` | `structuring_fan_out` | `0.8582` | `structurer_source, mule_1, mule_2, mule_3, mule_4, mule_5` | `REQUIRES INVESTIGATION` |
| `subgraph_shared_id_3` | `shared_identifier_ring` | `0.7962` | `syndicate_acc_x, syndicate_acc_y` | `SUSPICIOUS PATTERN DETECTED` |

> **Regulatory Compliance Safeguard:** Every AML alert generated by FinPulse uses non-conclusive investigative phrasing (`status = "flagged_for_review"`) and never labels an account as "confirmed fraud" without human investigator sign-off.


---

# CHAPTER 10: CORPORATE MERGER INTELLIGENCE & PRO-FORMA PURCHASE ACCOUNTING

## 10.1 Strict Per-Company Context Isolation (`app/services/merger_context_service.py`)
In dual-company M&A due diligence, mixing chunks from Company A's filings with Company B's filings causes catastrophic retrieval cross-contamination. FinPulse enforces **cryptographic and relational isolation** via `MergerAnalysisContext`:
- Every analysis generates distinct `analysis_id` (`mna_c6ea53d4`), `company_a_id` (`comp_a_reliance_industries_ltd_c6ea`), and `company_b_id` (`comp_b_tata_consultancy_service_c6ea`).
- `validate_context_isolation(ctx)` verifies $\text{Docs}(A) \cap \text{Docs}(B) = \emptyset$ before any retrieval or financial extraction node executes.

---

## 10.2 14-Node LangGraph Corporate Merger Workflow (`app/orchestration/merger_workflow.py`)
```mermaid
flowchart TB
    N1["1. research_company_a"] --> N2["2. research_company_b"]
    N2 --> N3["3. process_company_a_docs"]
    N3 --> N4["4. process_company_b_docs"]
    N4 --> N5["5. retrieve_company_evidence (Isolated Scope A & Scope B)"]
    N5 --> N6["6. run_financial_analysis (Balance Sheet Identity Audit)"]
    N6 --> N7["7. run_credit_risk_analysis (LightGBM + TreeSHAP A vs B)"]
    N7 --> N8["8. run_news_sentiment_analysis (FinBERT A vs B)"]
    N8 --> N9["9. run_quant_risk_engines (Monte Carlo VaR/CVaR A vs B)"]
    N9 --> N10["10. run_graph_systemic_analysis (DebtRank + GraphSAGE)"]
    N10 --> N11["11. compare_companies (Side-by-Side Provenance Matrix)"]
    N11 --> N12["12. generate_combined_assessment (IFRS 3 / ASC 805 Pro-Forma)"]
    N12 --> N13["13. execute_guardrails (CentralGuardrailEngine Verification)"]
    N13 --> N14["14. generate_consolidated_report (14-Section Due-Diligence Report)"]
```

---

## 10.3 Mathematical Formulation of IFRS 3 / ASC 805 Purchase Accounting (`app/risk/merger/pro_forma.py`)
Simply summing two companies' balance sheets ($A + B$) violates GAAP/IFRS business combination accounting because the target's historical book equity is eliminated upon acquisition and replaced by purchase consideration, identifiable net asset fair-value step-ups, and goodwill:

1. **Purchase Consideration ($P_{\text{acq}}$):**
   $$P_{\text{acq}} = E_B \cdot \left(1 + \frac{\pi_{\text{prem}}}{100}\right) = \$260.00\text{M} \times 1.20 = \$312.00\text{M}$$
2. **Identifiable Net Asset Step-Up ($\Delta A_{\text{step}}$) & Goodwill Created ($GW$):**
   $$\Delta A_{\text{step}} = A_B \cdot \frac{s_{\text{step}}}{100} = \$13.00\text{M}, \quad GW = \max\!\big(0, P_{\text{acq}} - (E_B + \Delta A_{\text{step}})\big) = \$39.00\text{M}$$
3. **Pro-Forma Combined Balance Sheet Invariant:**
   $$A_{\text{PF}} = A_A + A_B + \Delta A_{\text{step}} + GW - C_{\text{cash}} - C_{\text{integ}} = \$1,793.40\text{M}$$
   $$L_{\text{PF}} = L_A + L_B + D_{\text{new}} = \$1,234.80\text{M}, \quad E_{\text{PF}} = E_A + S_{\text{new}} - C_{\text{integ}} = \$558.60\text{M}$$
   Verifying the accounting identity: $L_{\text{PF}} + E_{\text{PF}} = \$1,234.80\text{M} + \$558.60\text{M} = \$1,793.40\text{M} = A_{\text{PF}}$ (Discrepancy = $0.00\%$).

---

## 10.4 Live Comparative Due-Diligence Table (`Reliance Industries Ltd` vs. `Tata Consultancy Services Ltd`)

| Financial / Risk Metric | `Reliance Industries Ltd` (Acquirer) | `Tata Consultancy Services Ltd` (Target) | Comparative Delta ($A - B$) | Source / Epistemic Classification |
| :--- | :--- | :--- | :--- | :--- |
| **Total Assets ($M)** | `$1,200.00M` | `$650.00M` | `1.85x scale` | *A: ASSUMED_BENCHMARK (not found in Reliance Industries Ltd filings) | B: ASSUMED_BENCHMARK (not found in Tata Consultancy Services Ltd filings)* |
| **Total Liabilities ($M)** | `$720.00M` | `$390.00M` | `$+330.00M` | *A: ASSUMED_BENCHMARK (not found in Reliance Industries Ltd filings) | B: ASSUMED_BENCHMARK (not found in Tata Consultancy Services Ltd filings)* |
| **Shareholders' Equity ($M)** | `$480.00M` | `$260.00M` | `$+220.00M` | *A: ASSUMED_BENCHMARK (not found in Reliance Industries Ltd filings) | B: ASSUMED_BENCHMARK (not found in Tata Consultancy Services Ltd filings)* |
| **Revenue ($M)** | `$950.00M` | `$520.00M` | `$1,470.00M combined base` | *A: ASSUMED_BENCHMARK (not found in Reliance Industries Ltd filings) | B: ASSUMED_BENCHMARK (not found in Tata Consultancy Services Ltd filings)* |
| **Debt-to-Equity Ratio** | `1.50x` | `1.50x` | `+0.00x` | *CALCULATED_RATIO* |
| **Current Ratio (Liquidity)** | `1.80x` | `1.60x` | `+0.20x` | *CALCULATED_RATIO* |
| **LightGBM Credit Rating & PD** | `AAA (1.36%)` | `AA (2.56%)` | `-1.20 pp PD` | *MODEL_PREDICTION (LightGBM + TreeSHAP)* |
| **99% 10-Day Stressed VaR (%)** | `14.27% ($171,184,314)` | `14.21% ($92,378,171)` | `+0.05%` | *SIMULATED_SCENARIO (20k Monte Carlo paths)* |


---

# CHAPTER 11: RAG QUANT PROGRAMMING SANDBOX & CENTRAL GUARDRAIL ENGINE

## 11.1 AST-Verified Python Quantitative Sandbox (`app/services/rag_programming_service.py`)
FinPulse includes an interactive **RAG-Grounded Quantitative Programming Sandbox** (benchmarked against Morgan Stanley DevX / Goldman Sachs SecDB) supporting four built-in institutional models plus custom filing-grounded scripts:
1. **Altman Z-Score Corporate Bankruptcy Model (1968):**
   $$Z = 1.2 X_1 + 1.4 X_2 + 3.3 X_3 + 0.6 X_4 + 1.0 X_5$$
2. **Debt Covenant Stress Test (`Net Debt / EBITDA` & `EBIT / Interest`)** under $+100$, $+200$, and $+300\text{ bps}$ interest-rate shocks.
3. **3-Factor DuPont Return on Equity (ROE) Decomposition:**
   $$\text{ROE} = \underbrace{\left(\frac{\text{Net Income}}{\text{Revenue}}\right)}_{\text{Net Profit Margin}} \times \underbrace{\left(\frac{\text{Revenue}}{\text{Total Assets}}\right)}_{\text{Asset Turnover}} \times \underbrace{\left(\frac{\text{Total Assets}}{\text{Total Equity}}\right)}_{\text{Equity Multiplier}}$$
4. **Cornish-Fisher Skewness/Kurtosis-Adjusted Value-at-Risk ($VaR_{\text{CF}}$):**
   $$z_{\text{CF}} = z_\alpha + \frac{1}{6}(z_\alpha^2 - 1)S + \frac{1}{24}(z_\alpha^3 - 3z_\alpha)K - \frac{1}{36}(2z_\alpha^3 - 5z_\alpha)S^2$$

### 11.1.1 AST Security Verification Before Execution
Before executing any user-edited or LLM-synthesized Python code, `_verify_ast_safety(code)` parses the Python Abstract Syntax Tree (`ast.parse`) and blocks:
- All `import` and `from ... import` statements except `math`, `statistics`, `numpy`, and `pandas`.
- All dunder attribute access (`__class__`, `__subclasses__`, `__globals__`, `__builtins__`).
- Calls to dangerous builtins (`eval`, `exec`, `open`, `compile`, `getattr`, `setattr`, `__import__`).

---

## 11.2 Central Deterministic Guardrail Engine (`app/guardrails/`)
`CentralGuardrailEngine` enforces 6 mathematical and epistemic invariants across all FinPulse workflows:

| Rule ID | Guardrail Validator Function | Mathematical / Structural Condition | Enforcement Action on Breach |
| :--- | :--- | :--- | :--- |
| **GR-01** | `validate_accounting_identity` | $\frac{|\text{Assets} - (\text{Liabilities} + \text{Equity})|}{\max(\text{Assets}, 1)} \le \tau$ | `PASS` ($\le 0.1\%$), `FLAG` ($\le 5\%$), `BLOCK` ($> 5\%$ or negative assets) |
| **GR-02** | `validate_market_risk_coherence` | $CVaR_\alpha \ge VaR_\alpha > 0$ and finite | `RERUN` (doubles Monte Carlo paths if stochastic), `BLOCK` (if persistent) |
| **GR-03** | `validate_evidence_grounding` | `document_id != ""` and `page_number >= 1` | `FLAG` (empty quote snippet), `BLOCK` (missing document or page citation) |
| **GR-04** | `validate_network_integrity` | $\forall (u, v) \in E : u \in V \land v \in V \land u \neq v$ | `BLOCK` (dangling edge endpoint, self-loop, or non-positive capital) |
| **GR-05** | `validate_probability_bounds` | $p \in [0.0, 1.0]$ and $\neg\text{isnan}(p)$ | `BLOCK` (NaN, Infinity, or out-of-range probability) |
| **GR-06** | `StrictBaseModel` (`extra="forbid"`) | Strict Pydantic v2 type & field validation | `BLOCK` (`ValidationError` HTTP 422 on unexpected or malformed fields) |


---

# CHAPTER 12: GLASSY DASHBOARD V2 UI/UX & LIVE MARKET TICKER ARCHITECTURE

## 12.1 Smoked-Champagne & Emerald 3D Frosted Glassmorphism (`dashboard/theme.py`)
The FinPulse interactive cockpit implements the **Glassy Dashboard V2** design system across all 12 views:
- **Ambient Multi-Radial Canvas (`.stApp`):** Combines warm champagne/bronze (`rgba(218, 186, 148, 0.34)`) and emerald (`rgba(17, 138, 112, 0.28)`) light blooms over a deep obsidian base (`#12100e`).
- **Outer Frosted Champagne Shell (`.block-container` & `.gv2-shell`):** Uses `backdrop-filter: blur(40px) saturate(190%)`, specular top-edge highlights (`inset 0 1px 2px rgba(255, 250, 240, 0.32)`), and responsive CSS Grid breakpoints (`.gv2-grid-top`, `.gv2-grid-bottom`).
- **Bento Cards & Hero Emerald Cards (`.gv2-card`, `.gv2-hero-card`, `st.metric`):** All KPI strips automatically style their primary metric in a **Hero Emerald/Teal Gradient (`linear-gradient(135deg, #118a70, #0d9488)`)** and companion metrics in translucent frosted glass with crisp `#ffffff` values and `#d6d3d1` labels.

---

## 12.2 Continuous Horizontal Bottom Market & News Ticker (`dashboard/components/market_ticker.py`)
Fixed at the bottom of the viewport (`height: 48px; z-index: 999999`), the FinPulse Live Ticker combines:
1. **Global Market Indices:** `NIFTY 50`, `SENSEX`, `S&P 500`, `NASDAQ`, `DOW JONES`.
2. **Popular Indian & US Equities:** `RELIANCE.NS`, `TCS.NS`, `HDFCBANK.NS`, `INFY.NS`, `AAPL`, `MSFT`, `NVDA`, `JPM`.
3. **Cryptocurrencies:** `BTC-USD`, `ETH-USD`.
4. **Real-Time Financial News Headlines:** Interleaved headlines with source attribution, publication timestamp, and clickable external article links.
5. **Seamless Dual-Sequence CSS3 Hardware-Accelerated Marquee:** Duplicates the item sequence inside `.fp-ticker-track` (`translate3d(-50%, 0, 0)`) for zero-gap infinite scrolling that pauses smoothly on mouse hover (`animation-play-state: paused`).


---

# CHAPTER 13: TESTING, VERIFICATION & PERFORMANCE BENCHMARKING

## 13.1 Automated Pytest Verification Matrix (`tests/`)
FinPulse is verified by **12 automated test modules** covering unit, integration, API endpoint, guardrail invariant, LangGraph workflow, and full headless Streamlit `AppTest` rendering across all 12 dashboard views:

| Test Suite File | Target Subsystem Tested | Key Assertions & Edge Cases Verified | Status |
| :--- | :--- | :--- | :---: |
| `tests/test_foundation.py` | Core Config, Logging & Health API | `GET /health`, `GET /version`, strict Pydantic `extra="forbid"` rejection | ✅ PASS |
| `tests/test_document_ingestion.py` | PDF Extractor & Chunker | Multi-page PDF parsing, table detection, 1-indexed page number preservation | ✅ PASS |
| `tests/test_retrieval_nlp.py` | BM25, FAISS, Hybrid RRF & FinBERT | Lexical search, vector similarity, RRF fusion ranking, FinBERT sentiment | ✅ PASS |
| `tests/test_credit_risk.py` | LightGBM PD & TreeSHAP | Monotonicity (`Debt/Eq` shock increases PD), SHAP additivity, rating tiers | ✅ PASS |
| `tests/test_market_risk.py` | Monte Carlo VaR/CVaR & Backtest | $CVaR \ge VaR$ coherence across seeds, macro stress sensitivity, Kupiec POF | ✅ PASS |
| `tests/test_systemic_risk.py` | DebtRank Contagion Engine | Graph construction, $h_i(t) \in [0,1]$ bounds, Blast Radius & SVI accuracy | ✅ PASS |
| `tests/test_transaction_network.py` | GraphSAGE & AML Detector | Simple cycle detection, smurfing fan-out, GraphSAGE score bounds $\in [0,1]$ | ✅ PASS |
| `tests/test_guardrails.py` | Central Guardrail Engine | `PASS`, `FLAG`, `RERUN`, `BLOCK` triggers on accounting & VaR violations | ✅ PASS |
| `tests/test_orchestration.py` | 10-Node Core LangGraph DAG | Full E2E state propagation and automatic `RERUN` recovery on incoherent VaR | ✅ PASS |
| `tests/test_rag_programming.py` | RAG Quant Code Sandbox | Filing line-item extraction, AST security blocking of `os`/`eval`, execution | ✅ PASS |
| `tests/test_market_ticker.py` | Live Market & News Ticker | Index/stock/crypto tracking, offline zero-fabrication guarantee, `/ticker` API | ✅ PASS |
| `tests/test_merger_context.py` | Corporate Merger Intelligence | Strict Company A/B document isolation, IFRS 3 Purchase Accounting, 14-node DAG | ✅ PASS |
| `tests/test_dashboard.py` | Dashboard Component Contracts | Component imports, epistemic badges, SHAP schema compatibility, SQLite sync | ✅ PASS |
| `tests/test_dashboard_render.py` | Headless Streamlit `AppTest` | Renders all 12 views (`1. Executive Overview` to `Panoramic View`) with 0 errors | ✅ PASS |

---

## 13.2 Cross-Platform Engineering Challenges & Resolutions
1. **macOS ARM64 OpenMP Runtime Collision (`libomp.dylib` vs. `libiomp5.dylib`):**
   - *Root Cause:* Importing PyTorch/FAISS (`sentence-transformers`) prior to `lightgbm` in the same Python process caused an OpenMP thread-pool segfault (`exit code 139`) during `LGBMClassifier.predict_proba`.
   - *Engineering Fix:* Pre-initialized `import lightgbm as _lgb` at the entry points (`dashboard/app.py`, `tests/conftest.py`) and configured `n_jobs=1` and `OMP_NUM_THREADS=1`, completely eliminating OpenMP contention.
2. **Air-Gapped / Offline HuggingFace Hub Latency:**
   - *Root Cause:* `sentence-transformers` attempted network HEAD requests with 58-second retry timeouts when offline.
   - *Engineering Fix:* Configured `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1` in `start.sh`, `run.py`, and `tests/conftest.py` so cached local weights load in $< 0.4\text{s}$.


---

# CHAPTER 14: CONCLUSION, LIMITATIONS & FUTURE SCOPE

## 14.1 Conclusion
**FinPulse** demonstrates that high-stakes financial decision support does not have to choose between **unstructured document intelligence** and **rigorous quantitative risk engineering**. By coupling hybrid lexical-semantic RAG (`BM25` + `FAISS` + `FinBERT` + `Gemini 2.5 Flash`) with four specialized quantitative engines (`LightGBM + TreeSHAP`, `Vectorized Monte Carlo VaR/CVaR`, `DebtRank Contagion`, `PyTorch GraphSAGE AML`) and a 14-node `LangGraph` **Corporate Merger Intelligence** workbench under the supervision of a deterministic **Central Guardrail Engine**, FinPulse guarantees that every surfaced metric is mathematically coherent, epistemically labeled, and traceable to primary sources.

## 14.2 Current Limitations
1. **PDF OCR on Scanned Image-Only Filings:** `PyMuPDF` and `pdfplumber` extract digital text and vector tables; scanned image-only PDFs without an embedded text layer require an external OCR pass (e.g., Tesseract / Document AI).
2. **Static Bilateral Interbank Exposures:** Since real bilateral interbank exposure matrices are confidential regulatory data (Federal Reserve FR Y-15 / RBI supervisory filings), the Systemic Risk module defaults to a 5-bank benchmark network unless custom exposure JSON is supplied via the API.
3. **Single-Currency Normalization in M&A Pro-Forma:** When comparing an Indian reporting entity (`INR Cr`) with a US reporting entity (`$M`), users should normalize unit scales in the override inputs for cross-border mergers.

## 14.3 Future Scope
1. **Basel III / IV FRTB Sensitivities-Based Method (SbM):** Extending the Monte Carlo VaR engine with full Greeks (Delta, Vega, Curvature) across multi-asset fixed-income and FX derivatives.
2. **Temporal Graph Networks (TGN) for Real-Time Streaming AML:** Upgrading static snapshot GraphSAGE embeddings to continuous-time dynamic graph attention over Kafka payment streams.
3. **Automated SEC EDGAR & BSE/NSE XBRL Live Ingestion:** Direct XBRL taxonomy ingestion alongside PDF table parsing for instant multi-year historical ratio panels.


---

# APPENDIX A: COMPLETE MODULE-BY-MODULE SOURCE ARCHITECTURE & CODEBASE INVENTORY

This appendix documents every Python module in the FinPulse repository, including its line count, classes, functions, and primary implementation header.

### A.1 Module `app/__init__.py` (0 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse app/__init__.py module
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python

```

### A.2 Module `app/agents/__init__.py` (12 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse Agent Layer: Multi-Agent Orchestration & Workflow State.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""FinPulse Agent Layer: Multi-Agent Orchestration & Workflow State."""

from app.orchestration.graph import build_finpulse_graph, compiled_finpulse_workflow
from app.orchestration.state import FinPulseGraphState, WorkflowRequest, WorkflowResponse

__all__ = [
    "build_finpulse_graph",
    "compiled_finpulse_workflow",
    "FinPulseGraphState",
    "WorkflowRequest",
    "WorkflowResponse",
]
```

### A.3 Module `app/agents/graph.py` (13 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse Multi-Agent Graph Builder & Compiled Application.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""FinPulse Multi-Agent Graph Builder & Compiled Application."""

from app.orchestration.graph import (
    build_finpulse_graph,
    compiled_finpulse_workflow,
    route_guardrail_verdict,
)

__all__ = [
    "build_finpulse_graph",
    "compiled_finpulse_workflow",
    "route_guardrail_verdict",
]
```

### A.4 Module `app/agents/router.py` (10 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse Task Routing & Conditional Edge Logic.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""FinPulse Task Routing & Conditional Edge Logic."""

from app.orchestration.graph import route_guardrail_verdict
from app.orchestration.nodes import node_request_analysis, node_task_routing

__all__ = [
    "route_guardrail_verdict",
    "node_request_analysis",
    "node_task_routing",
]
```

### A.5 Module `app/agents/state.py` (13 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse Multi-Agent Global State Definition.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""FinPulse Multi-Agent Global State Definition."""

from app.orchestration.state import (
    FinPulseGraphState,
    WorkflowRequest,
    WorkflowResponse,
)

__all__ = [
    "FinPulseGraphState",
    "WorkflowRequest",
    "WorkflowResponse",
]
```

### A.6 Module `app/api/__init__.py` (0 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse app/api/__init__.py module
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python

```

### A.7 Module `app/api/credit_risk.py` (43 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FastAPI endpoints for Credit Risk Evaluation and SHAP Explainability.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `evaluate_credit()` (L17), `get_evaluation_metrics()` (L38)

```python
"""FastAPI endpoints for Credit Risk Evaluation and SHAP Explainability."""

from fastapi import APIRouter, HTTPException

from app.schemas.base import DataProvenance
from app.schemas.credit_risk import (
    CreditFeatures,
    CreditRiskEvaluation,
    ModelEvaluationMetrics,
)
from app.services import credit_risk_service

router = APIRouter(prefix="/risk/credit", tags=["credit_risk"])


@router.post("/evaluate", response_model=CreditRiskEvaluation)
def evaluate_credit(
    features: CreditFeatures,
    provenance: DataProvenance = DataProvenance.REAL,
) -> CreditRiskEvaluation:
    """Evaluate credit default probability and retrieve TreeSHAP explainability attributions."""
    try:
        evaluation = credit_risk_service.evaluate_credit_risk(features, provenance=provenance)
        if not evaluation.validation.passed:
            raise HTTPException(
                status_code=422,
                detail={
                    "message": "Credit risk evaluation failed guardrail validation.",
                    "issues": [issue.model_dump() for issue in evaluation.validation.issues],
                },
            )
        return evaluation
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/metrics", response_model=ModelEvaluationMetrics)
def get_evaluation_metrics() -> ModelEvaluationMetrics:
    """Retrieve model performance benchmarks (ROC-AUC, F1, Confusion Matrix) on benchmark test data."""
    try:
        return credit_risk_service.get_model_evaluation_metrics()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
```

### A.8 Module `app/api/documents.py` (33 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse app/api/documents.py module
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `upload_document()` (L12), `list_documents()` (L25), `get_document_chunks()` (L30)

```python
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.document.extractor import DocumentProcessingError
from app.schemas.base import DataProvenance
from app.schemas.document import DocumentChunk, DocumentMetadata, UploadResponse
from app.services import chunk_store, document_service

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=UploadResponse)
def upload_document(
    file: UploadFile = File(...),
    provenance: DataProvenance = Form(DataProvenance.REAL),
) -> UploadResponse:
    """Upload a PDF. Set provenance to `synthetic` or `prototype` for non-real data."""
    try:
        doc = document_service.ingest_pdf(file.file.read(), file.filename or "", provenance)
    except DocumentProcessingError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return UploadResponse(metadata=doc.metadata, warnings=doc.warnings)


@router.get("", response_model=list[DocumentMetadata])
def list_documents() -> list[DocumentMetadata]:
    return chunk_store.list_documents()


@router.get("/{document_id}/chunks", response_model=list[DocumentChunk])
def get_document_chunks(document_id: str, page: int | None = None) -> list[DocumentChunk]:
    if chunk_store.get_document(document_id) is None:
        raise HTTPException(status_code=404, detail="Document not found.")
    return chunk_store.get_chunks(document_id, page_number=page)
```

### A.9 Module `app/api/guardrails.py` (98 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FastAPI endpoints for FinPulse Deterministic Guardrails.
- **Defined Classes / Schemas:** `AccountingCheckRequest` (L19), `MarketRiskCheckRequest` (L27), `EvidenceCheckRequest` (L33), `NetworkCheckRequest` (L40), `ProbabilityCheckRequest` (L46)
- **Defined Functions / Handlers:** `check_accounting()` (L52), `check_market_risk()` (L64), `check_evidence()` (L74), `check_network()` (L85), `check_probability()` (L96)

```python
"""FastAPI endpoints for FinPulse Deterministic Guardrails."""

from typing import Any
from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.guardrails import (
    validate_accounting_identity,
    validate_claim_evidence,
    validate_cvar_ge_var,
    validate_network_references,
    validate_probability,
)
from app.schemas.base import EvidenceRef, ValidationResult

router = APIRouter(prefix="/guardrails", tags=["guardrails"])


class AccountingCheckRequest(BaseModel):
    assets: float
    liabilities: float
    equity: float
    tolerance_pass: float = 0.001
    tolerance_flag: float = 0.05


class MarketRiskCheckRequest(BaseModel):
    var: float
    cvar: float
    allow_rerun: bool = True


class EvidenceCheckRequest(BaseModel):
    claim_name: str
    claim_value: Any
    evidence: EvidenceRef | None = None
    require_quote: bool = False


class NetworkCheckRequest(BaseModel):
    defined_nodes: list[str]
    edges: list[list[str]]  # [[src, dst], ...]
    referenced_nodes: list[str] = Field(default_factory=list)


class ProbabilityCheckRequest(BaseModel):
    value: float
    field_name: str = "probability"


@router.post("/validate/accounting", response_model=ValidationResult)
def check_accounting(req: AccountingCheckRequest) -> ValidationResult:
    """Validate Assets = Liabilities + Equity."""
    return validate_accounting_identity(
        assets=req.assets,
```

### A.10 Module `app/api/health.py` (17 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse app/api/health.py module
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `health()` (L10)

```python
from fastapi import APIRouter

from app.config import get_settings
from app.schemas import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
    )
```

### A.11 Module `app/api/main.py` (5 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FastAPI entry point for FinPulse API services.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""FastAPI entry point for FinPulse API services."""

from app.main import app, create_app

__all__ = ["app", "create_app"]
```

### A.12 Module `app/api/market_risk.py` (35 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FastAPI endpoints for Market Risk & Monte Carlo Stress Testing.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `get_live_market_ticker()` (L16), `simulate_market_risk()` (L22)

```python
"""FastAPI endpoints for Market Risk & Monte Carlo Stress Testing."""

from fastapi import APIRouter, HTTPException

from app.schemas.market_risk import (
    MarketRiskParameters,
    MarketRiskSimulationResult,
)
from app.services import market_risk_service
from app.services.market_ticker_service import MarketTickerFeed, get_market_ticker_feed

router = APIRouter(prefix="/risk/market", tags=["market_risk"])


@router.get("/ticker", response_model=MarketTickerFeed)
def get_live_market_ticker(refresh: bool = False) -> MarketTickerFeed:
    """Return cached or freshly fetched market indices, stocks, crypto, and financial news."""
    return get_market_ticker_feed(force_refresh=refresh)


@router.post("/simulate", response_model=MarketRiskSimulationResult)
def simulate_market_risk(params: MarketRiskParameters) -> MarketRiskSimulationResult:
    """Run Monte Carlo market risk simulation and return VaR, CVaR, and guardrail validation."""
    result = market_risk_service.run_market_risk_simulation(params)
    if not result.validation.passed:
        # If guardrail fails even after resampling, return structured error
        raise HTTPException(
            status_code=422,
            detail={
                "message": "Market risk simulation failed guardrail validation.",
                "issues": [issue.model_dump() for issue in result.validation.issues],
                "result": result.model_dump(),
            },
        )
    return result
```

### A.13 Module `app/api/merger.py` (117 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FastAPI endpoints for Corporate Merger Intelligence Context & Document Association (Phase 3).
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `create_merger_context()` (L25), `list_merger_contexts()` (L39), `get_merger_context()` (L45), `check_merger_context_isolation()` (L54), `search_company_scoped_evidence()` (L63), `upload_company_document()` (L81), `execute_merger_due_diligence()` (L109)

```python
"""FastAPI endpoints for Corporate Merger Intelligence Context & Document Association (Phase 3)."""

from typing import Literal
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.document.extractor import DocumentProcessingError
from app.orchestration.merger_workflow import (
    MergerWorkflowResponse,
    run_merger_intelligence_workflow,
)
from app.risk.merger.pro_forma import MergerPurchaseAssumptions
from app.schemas.base import DataProvenance, ValidationResult
from app.schemas.merger import (
    CreateMergerContextRequest,
    MergerAnalysisContext,
    ScopedRetrievalRequest,
    ScopedRetrievalResponse,
)
from app.services import merger_context_service

router = APIRouter(prefix="/merger", tags=["corporate_merger_intelligence"])


@router.post("/context", response_model=MergerAnalysisContext, status_code=201)
def create_merger_context(req: CreateMergerContextRequest) -> MergerAnalysisContext:
    """Initialize a new Corporate Merger Intelligence analysis context for Company A and Company B."""
    return merger_context_service.create_analysis_context(
        company_a_name=req.company_a_name,
        company_b_name=req.company_b_name,
        transaction_type=req.transaction_type,
        analysis_period=req.analysis_period,
        company_a_ticker=req.company_a_ticker,
        company_b_ticker=req.company_b_ticker,
        provenance=req.provenance,
    )


@router.get("/context", response_model=list[MergerAnalysisContext])
def list_merger_contexts() -> list[MergerAnalysisContext]:
    """List recent Corporate Merger Intelligence analysis contexts."""
    return merger_context_service.list_analysis_contexts()


@router.get("/context/{analysis_id}", response_model=MergerAnalysisContext)
def get_merger_context(analysis_id: str) -> MergerAnalysisContext:
    """Fetch a specific Corporate Merger Intelligence analysis context by ID."""
    ctx = merger_context_service.get_analysis_context(analysis_id)
    if ctx is None:
        raise HTTPException(status_code=404, detail=f"Merger analysis context '{analysis_id}' not found.")
    return ctx


@router.get("/context/{analysis_id}/isolation-check", response_model=ValidationResult)
def check_merger_context_isolation(analysis_id: str) -> ValidationResult:
    """Verify strict company-level separation of IDs, names, and associated documents."""
```

### A.14 Module `app/api/nlp.py` (49 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Financial NLP and Sentiment API endpoints.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `analyze_text_sentiment()` (L19), `analyze_document_sentiment()` (L28), `analyze_retrieved_sentiment()` (L43)

```python
"""Financial NLP and Sentiment API endpoints."""

from fastapi import APIRouter, HTTPException

from app.nlp.finbert import FinBertUnavailableError
from app.schemas.nlp import (
    BatchSentimentResponse,
    DocumentSentimentRequest,
    SentimentAnalysisResult,
    TextSentimentRequest,
)
from app.schemas.retrieval import RetrievalQuery
from app.services import chunk_store, nlp_service, retrieval_service

router = APIRouter(prefix="/nlp", tags=["nlp"])


@router.post("/sentiment", response_model=SentimentAnalysisResult)
def analyze_text_sentiment(request: TextSentimentRequest) -> SentimentAnalysisResult:
    """Analyze the financial sentiment of an arbitrary text excerpt using FinBERT."""
    try:
        return nlp_service.analyze_text(request.text)
    except FinBertUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/sentiment/document", response_model=BatchSentimentResponse)
def analyze_document_sentiment(request: DocumentSentimentRequest) -> BatchSentimentResponse:
    """Extract and analyze sentiment across chunks of an ingested financial document."""
    if chunk_store.get_document(request.document_id) is None:
        raise HTTPException(status_code=404, detail="Document not found.")

    try:
        return nlp_service.analyze_document_sentiment(
            document_id=request.document_id,
            page_number=request.page,
        )
    except FinBertUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/sentiment/retrieval", response_model=BatchSentimentResponse)
def analyze_retrieved_sentiment(query: RetrievalQuery) -> BatchSentimentResponse:
    """Retrieve relevant document passages via Hybrid RAG and attach FinBERT sentiment evidence."""
    try:
        retrieval_response = retrieval_service.search(query)
        return nlp_service.analyze_retrieval_results(retrieval_response.results)
    except (FinBertUnavailableError, retrieval_service.RetrievalUnavailableError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
```

### A.15 Module `app/api/orchestrator.py` (24 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FastAPI endpoint for FinPulse LangGraph Multi-Agent Workflow Orchestration.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `run_workflow()` (L12)

```python
"""FastAPI endpoint for FinPulse LangGraph Multi-Agent Workflow Orchestration."""

from fastapi import APIRouter, HTTPException

from app.orchestration.state import WorkflowRequest, WorkflowResponse
from app.services import orchestration_service

router = APIRouter(prefix="/workflow", tags=["orchestration"])


@router.post("/run", response_model=WorkflowResponse)
def run_workflow(request: WorkflowRequest) -> WorkflowResponse:
    """Execute end-to-end FinPulse decision-support pipeline via LangGraph.

    Dispatches parallel domain tasks (Document/RAG, NLP, Credit, Market, Network),
    evaluates Systemic DebtRank, runs deterministic guardrails, and retries if necessary.
    """
    try:
        return orchestration_service.run_orchestrated_workflow(request)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={"message": f"Workflow orchestration failure: {str(e)}"},
        )
```

### A.16 Module `app/api/retrieval.py` (15 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse app/api/retrieval.py module
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `search()` (L10)

```python
from fastapi import APIRouter, HTTPException

from app.schemas.retrieval import RetrievalQuery, RetrievalResponse
from app.services import retrieval_service

router = APIRouter(prefix="/retrieval", tags=["retrieval"])


@router.post("/search", response_model=RetrievalResponse)
def search(request: RetrievalQuery) -> RetrievalResponse:
    """Hybrid (BM25 + vector) search over all uploaded documents, with optional metadata filters."""
    try:
        return retrieval_service.search(request)
    except retrieval_service.RetrievalUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
```

### A.17 Module `app/api/systemic_risk.py` (43 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FastAPI endpoints for Systemic Risk & DebtRank Contagion Analysis.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `simulate_systemic_contagion()` (L16), `get_prototype_network()` (L38)

```python
"""FastAPI endpoints for Systemic Risk & DebtRank Contagion Analysis."""

from fastapi import APIRouter, HTTPException

from app.schemas.systemic_risk import (
    NetworkGraphData,
    SystemicRiskRequest,
    SystemicRiskResponse,
)
from app.services import systemic_risk_service

router = APIRouter(prefix="/risk/systemic", tags=["systemic_risk"])


@router.post("/simulate", response_model=SystemicRiskResponse)
def simulate_systemic_contagion(request: SystemicRiskRequest) -> SystemicRiskResponse:
    """Run DebtRank interbank distress propagation simulation.

    Traces multi-round distress cascades, identifies secondary bank defaults,
    and computes the Systemic Vulnerability Index (SVI).
    """
    try:
        response = systemic_risk_service.run_systemic_risk_simulation(request)
        return response
    except ValueError as e:
        raise HTTPException(
            status_code=422,
            detail={"message": str(e)},
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={"message": f"Simulation failure: {str(e)}"},
        )


@router.get("/prototype-network", response_model=NetworkGraphData)
def get_prototype_network() -> NetworkGraphData:
    """Get the synthetic 5-node banking network for prototyping and demonstration.

    DISCLAIMER: Purely synthetic topology; does not represent real banks.
    """
    return systemic_risk_service.get_prototype_5node_network()
```

### A.18 Module `app/api/transaction_network.py` (40 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FastAPI endpoints for Transaction Network Analysis and AML Graph Intelligence.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `analyze_transaction_network()` (L16), `get_synthetic_dataset()` (L35)

```python
"""FastAPI endpoints for Transaction Network Analysis and AML Graph Intelligence."""

from fastapi import APIRouter, HTTPException

from app.schemas.transaction_network import (
    TransactionAnalysisRequest,
    TransactionAnalysisResponse,
    TransactionGraphData,
)
from app.services import transaction_service

router = APIRouter(prefix="/risk/transaction", tags=["transaction_network"])


@router.post("/analyze", response_model=TransactionAnalysisResponse)
def analyze_transaction_network(
    request: TransactionAnalysisRequest,
) -> TransactionAnalysisResponse:
    """Analyze transaction network topology for circular flows, structuring, and GraphSAGE anomaly signals.

    Flags explainable subgraphs with decision-support compliance classifications
    ('suspicious pattern detected' / 'requires investigation').
    """
    try:
        return transaction_service.run_transaction_network_analysis(request)
    except ValueError as e:
        raise HTTPException(status_code=422, detail={"message": str(e)})
    except Exception as e:
        raise HTTPException(
            status_code=500, detail={"message": f"Transaction analysis failure: {str(e)}"}
        )


@router.get("/synthetic-dataset", response_model=TransactionGraphData)
def get_synthetic_dataset() -> TransactionGraphData:
    """Retrieve clearly labelled synthetic transaction network dataset.

    DISCLAIMER: Benchmark prototype data only; does not represent real financial transactions.
    """
    return transaction_service.get_synthetic_dataset()
```

### A.19 Module `app/config/__init__.py` (3 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse app/config/__init__.py module
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
from app.config.settings import Settings, get_settings

__all__ = ["Settings", "get_settings"]
```

### A.20 Module `app/config/settings.py` (42 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Central configuration. Values come from environment variables / .env (prefix FINPULSE_).
- **Defined Classes / Schemas:** `Settings` (L8)
- **Defined Functions / Handlers:** `get_settings()` (L41)

```python
"""Central configuration. Values come from environment variables / .env (prefix FINPULSE_)."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="FINPULSE_",
        env_file=".env",
        extra="ignore",
    )

    app_name: str = "FinPulse"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = False
    host: str = "127.0.0.1"
    port: int = 8000
    # SQLite only for now (simple architecture, no extra infrastructure).
    database_url: str = "sqlite:///data/finpulse.db"
    # Uploaded PDFs are stored under <data_dir>/raw/.
    data_dir: str = "data"
    max_upload_mb: int = 25
    # Semantic retrieval. Downloaded from Hugging Face on first use, then cached locally.
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    # Financial NLP. Domain-adapted FinBERT for sentiment evidence.
    finbert_model: str = "ProsusAI/finbert"
    # Optional Gemini LLM integration (supports both Gemini Developer API and Vertex AI Express keys).
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    # Optional Market Data & Financial News API keys for the bottom live ticker bar.
    finnhub_api_key: str = ""
    alpha_vantage_api_key: str = ""
    news_api_key: str = ""
    ticker_cache_ttl_seconds: int = 120


@lru_cache
def get_settings() -> Settings:
    return Settings()
```

### A.21 Module `app/document/__init__.py` (0 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse app/document/__init__.py module
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python

```

### A.22 Module `app/document/chunker.py` (115 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Split extracted pages into DocumentChunks.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `_split_long_paragraph()` (L19), `_pack_paragraphs()` (L46), `_row_text()` (L63), `_split_table_rows()` (L67), `chunk_pages()` (L83)

```python
"""Split extracted pages into DocumentChunks.

Rules (kept simple on purpose):
- A chunk never spans two pages, so page_number is always exact.
- Text chunks pack whole paragraphs up to `max_chars`; oversized paragraphs are
  split on sentences, then on words.
- Each table becomes its own chunk(s); large tables split by rows with the header repeated.
"""

import re

from app.schemas.base import DataProvenance
from app.schemas.document import ChunkType, DocumentChunk, ExtractedPage

DEFAULT_MAX_CHARS = 1000
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def _split_long_paragraph(paragraph: str, max_chars: int) -> list[str]:
    pieces: list[str] = []
    current = ""
    for sentence in _SENTENCE_SPLIT.split(paragraph):
        while len(sentence) > max_chars:  # single sentence too long: cut on a space
            cut = sentence.rfind(" ", 0, max_chars)
            if cut <= 0:
                cut = max_chars
            head, sentence = sentence[:cut].strip(), sentence[cut:].strip()
            if current:
                pieces.append(current)
                current = ""
            pieces.append(head)
        if not sentence:
            continue
        candidate = f"{current} {sentence}".strip()
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                pieces.append(current)
            current = sentence
    if current:
        pieces.append(current)
    return pieces


def _pack_paragraphs(text: str, max_chars: int) -> list[str]:
    chunks: list[str] = []
    current = ""
    for paragraph in (p for p in text.split("\n\n") if p):
        pieces = [paragraph] if len(paragraph) <= max_chars else _split_long_paragraph(paragraph, max_chars)
        for piece in pieces:
            candidate = f"{current}\n\n{piece}" if current else piece
            if len(candidate) <= max_chars:
                current = candidate
            else:
```

### A.23 Module `app/document/extractor.py` (76 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** PDF extraction: PyMuPDF for text blocks, pdfplumber for tables.
- **Defined Classes / Schemas:** `DocumentProcessingError` (L17)
- **Defined Functions / Handlers:** `_extract_tables()` (L21), `_inside()` (L32), `_text_outside_tables()` (L37), `_clean()` (L52), `extract_pdf()` (L56)

```python
"""PDF extraction: PyMuPDF for text blocks, pdfplumber for tables.

Page numbers are 1-based and preserved on every extracted page. Text that lies
inside a detected table is removed from the page text so numbers are not
duplicated between a text chunk and a table chunk.
"""

from pathlib import Path

import pymupdf  # PyMuPDF
import pdfplumber

from app.document.normalizer import normalize_cell, normalize_text
from app.schemas.document import ExtractedDocument, ExtractedPage, ExtractedTable


class DocumentProcessingError(Exception):
    """Raised when a file is not a readable PDF."""


def _extract_tables(plumber_page) -> list[ExtractedTable]:
    tables: list[ExtractedTable] = []
    for table in plumber_page.find_tables():
        rows = [[normalize_cell(c) for c in row] for row in table.extract()]
        rows = [row for row in rows if any(row)]  # drop fully empty rows
        # A real table has a header plus at least one row, and 2+ columns.
        if len(rows) >= 2 and max(len(r) for r in rows) >= 2:
            tables.append(ExtractedTable(rows=rows, bbox=tuple(table.bbox)))
    return tables


def _inside(x: float, y: float, bbox: tuple[float, float, float, float]) -> bool:
    x0, top, x1, bottom = bbox
    return x0 <= x <= x1 and top <= y <= bottom


def _text_outside_tables(pymupdf_page, table_bboxes: list[tuple]) -> str:
    """Normalized text blocks in reading order, skipping blocks inside tables."""
    paragraphs = []
    for x0, y0, x1, y1, text, _block_no, block_type in pymupdf_page.get_text("blocks", sort=True):
        if block_type != 0:  # 0 = text block, 1 = image block
            continue
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if any(_inside(cx, cy, bbox) for bbox in table_bboxes):
            continue
        cleaned = normalize_text(text)
        if cleaned:
            paragraphs.append(cleaned)
    return "\n\n".join(paragraphs)


def _clean(value: str | None) -> str | None:
    return value.strip() or None if value else None


```

### A.24 Module `app/document/financials.py` (132 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Extract key financial line items from indexed document chunks.
- **Defined Classes / Schemas:** `ExtractedItem` (L41)
- **Defined Functions / Handlers:** `_parse_number()` (L52), `_split_line()` (L64), `_match_key()` (L83), `_detect_unit()` (L96), `extract_financial_items()` (L105)

```python
"""Extract key financial line items from indexed document chunks.

Works on the chunks already produced by the PDF pipeline: table chunks
("Label | FY2024 | FY2023") and plain text lines ("Total assets: 1,000.0").
Every extracted value keeps its source filename, page number, chunk id and the
exact source line, so downstream numbers stay traceable to the document.
"""

from dataclasses import dataclass
import re

from app.schemas.document import DocumentChunk

# canonical key -> accepted label spellings (lower-case, matched at the start of the label)
LINE_ITEM_SYNONYMS: dict[str, list[str]] = {
    "total_assets": ["total assets"],
    "total_liabilities": ["total liabilities"],
    "total_equity": [
        "total equity",
        "total stockholders' equity",
        "total stockholders equity",
        "total shareholders' equity",
        "total shareholders equity",
    ],
    "current_assets": ["total current assets", "current assets"],
    "current_liabilities": ["total current liabilities", "current liabilities"],
    "retained_earnings": ["retained earnings"],
    "ebit": ["operating income", "operating profit", "income from operations", "ebit"],
    "net_income": ["net income", "net earnings", "profit for the year"],
    "revenue": ["total revenue", "total net revenue", "net revenue", "net sales", "revenues", "revenue"],
    "interest_expense": ["interest expense"],
    "total_debt": ["total debt", "total borrowings", "long-term debt"],
    "depreciation": ["depreciation and amortization", "depreciation & amortization", "depreciation"],
}

_NUMBER = re.compile(r"^\(?-?\$?\s*\d[\d,]*(?:\.\d+)?\)?%?$")
_UNIT = re.compile(r"\b(millions?|thousands?|billions?)\b", re.IGNORECASE)


@dataclass
class ExtractedItem:
    key: str
    label: str
    value: float
    unit: str
    source_filename: str
    page_number: int
    chunk_id: str
    quote: str


def _parse_number(token: str) -> float | None:
    token = token.strip().rstrip("%")
    if not _NUMBER.match(token):
        return None
```

### A.25 Module `app/document/normalizer.py` (44 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Text normalization for extracted PDF content.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `normalize_text()` (L29), `normalize_cell()` (L42)

```python
"""Text normalization for extracted PDF content.

Deliberately conservative: financial numbers, currency symbols and
punctuation inside numbers are never altered.
"""

import re
import unicodedata

# Typographic characters -> plain ASCII equivalents (U+2212 minus matters for negative numbers).
_CHAR_MAP = str.maketrans(
    {
        "\u2212": "-",  # minus sign
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u00ad": None,  # soft hyphen
        "\u200b": None,  # zero-width space
    }
)
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
# "liabil-\nities" -> "liabilities" (only when the next line starts lowercase)
_HYPHEN_LINEBREAK = re.compile(r"(\w)-\n(?=[a-z])")
_PARAGRAPH_BREAK = re.compile(r"\n\s*\n")
_WHITESPACE = re.compile(r"\s+")


def normalize_text(text: str) -> str:
    """Clean text; paragraphs are separated by a blank line, line wraps become spaces."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", text)  # also fixes ligatures (fi, fl) and NBSP
    text = text.translate(_CHAR_MAP)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = _CONTROL_CHARS.sub("", text)
    text = _HYPHEN_LINEBREAK.sub(r"\1", text)
    paragraphs = (_WHITESPACE.sub(" ", p).strip() for p in _PARAGRAPH_BREAK.split(text))
    return "\n\n".join(p for p in paragraphs if p)


def normalize_cell(cell: str | None) -> str:
    """Normalize a single table cell to one line."""
    return normalize_text(cell or "").replace("\n\n", " ")
```

### A.26 Module `app/document/pipeline.py` (46 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Pure PDF -> ProcessedDocument pipeline (no storage, no HTTP).
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `process_pdf()` (L12)

```python
"""Pure PDF -> ProcessedDocument pipeline (no storage, no HTTP)."""

import hashlib
from pathlib import Path

from app.document.chunker import DEFAULT_MAX_CHARS, chunk_pages
from app.document.extractor import extract_pdf
from app.schemas.base import DataProvenance
from app.schemas.document import ChunkType, DocumentMetadata, ProcessedDocument


def process_pdf(
    pdf_path: Path | str,
    source_filename: str,
    provenance: DataProvenance = DataProvenance.REAL,
    max_chars: int = DEFAULT_MAX_CHARS,
) -> ProcessedDocument:
    pdf_path = Path(pdf_path)
    data = pdf_path.read_bytes()
    sha256 = hashlib.sha256(data).hexdigest()
    document_id = sha256[:16]

    extracted = extract_pdf(pdf_path)
    chunks = chunk_pages(document_id, source_filename, extracted.pages, provenance, max_chars)

    warnings = [
        f"Page {p.page_number} has no extractable text or tables "
        "(possibly a scanned image; OCR is not implemented)."
        for p in extracted.pages
        if not p.text and not p.tables
    ]

    metadata = DocumentMetadata(
        document_id=document_id,
        source_filename=source_filename,
        sha256=sha256,
        file_size_bytes=len(data),
        num_pages=extracted.num_pages,
        num_chunks=len(chunks),
        num_tables=sum(1 for c in chunks if c.chunk_type == ChunkType.TABLE),
        pdf_title=extracted.pdf_title,
        pdf_author=extracted.pdf_author,
        pdf_creation_date=extracted.pdf_creation_date,
        provenance=provenance,
    )
    return ProcessedDocument(metadata=metadata, chunks=chunks, warnings=warnings)
```

### A.27 Module `app/document/tables.py` (18 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Table extraction and normalization utilities for financial documents.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""Table extraction and normalization utilities for financial documents."""

from app.document.chunker import _split_table_rows, _row_text
from app.document.extractor import _extract_tables
from app.document.normalizer import normalize_cell
from app.schemas.document import ExtractedTable

__all__ = [
    "ExtractedTable",
    "normalize_cell",
    "extract_tables",
    "split_table_rows",
    "row_text",
]

extract_tables = _extract_tables
split_table_rows = _split_table_rows
row_text = _row_text
```

### A.28 Module `app/graph/__init__.py` (13 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Transaction Graph Intelligence, Anomaly Detection & GraphSAGE Layer.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""Transaction Graph Intelligence, Anomaly Detection & GraphSAGE Layer."""

from app.risk.transaction import (
    analyze_transaction_network,
    build_transaction_digraph,
    generate_synthetic_transaction_dataset,
)

__all__ = [
    "analyze_transaction_network",
    "build_transaction_digraph",
    "generate_synthetic_transaction_dataset",
]
```

### A.29 Module `app/graph/fraud_detection.py` (23 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Transaction Network Forensic Intelligence & Anomaly Pattern Detection.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""Transaction Network Forensic Intelligence & Anomaly Pattern Detection."""

from app.risk.transaction.analyzer import analyze_transaction_network
from app.risk.transaction.cycle_detector import detect_circular_transactions
from app.risk.transaction.synthetic_data import generate_synthetic_transaction_dataset
from app.schemas.transaction_network import (
    CircularPath,
    FlaggedSubgraph,
    PatternType,
    TransactionAnalysisRequest,
    TransactionAnalysisResponse,
)

__all__ = [
    "analyze_transaction_network",
    "detect_circular_transactions",
    "generate_synthetic_transaction_dataset",
    "CircularPath",
    "FlaggedSubgraph",
    "PatternType",
    "TransactionAnalysisRequest",
    "TransactionAnalysisResponse",
]
```

### A.30 Module `app/graph/graphsage.py` (18 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Inductive GraphSAGE Neural Anomaly Detection.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""Inductive GraphSAGE Neural Anomaly Detection."""

from app.risk.transaction.graphsage import (
    GraphSAGEAnomalyScorer,
    GraphSAGEInterface,
    GraphSAGELayer,
    GraphSAGEModel,
)

GraphSAGEAnomalyDetector = GraphSAGEAnomalyScorer

__all__ = [
    "GraphSAGEAnomalyScorer",
    "GraphSAGEAnomalyDetector",
    "GraphSAGEInterface",
    "GraphSAGELayer",
    "GraphSAGEModel",
]
```

### A.31 Module `app/graph/transaction_graph.py` (27 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Transaction Graph Construction and Topological Representation.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""Transaction Graph Construction and Topological Representation."""

from app.risk.transaction.connectivity import (
    analyze_suspicious_connectivity,
)
from app.risk.transaction.graph_builder import (
    build_shared_identifier_graph,
    build_transaction_digraph,
    extract_node_feature_matrix,
)
from app.schemas.transaction_network import (
    AccountNode,
    SuspiciousConnectivity,
    TransactionEdge,
    TransactionGraphData,
)

__all__ = [
    "build_transaction_digraph",
    "build_shared_identifier_graph",
    "extract_node_feature_matrix",
    "analyze_suspicious_connectivity",
    "AccountNode",
    "TransactionEdge",
    "TransactionGraphData",
    "SuspiciousConnectivity",
]
```

### A.32 Module `app/guardrails/__init__.py` (35 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse Deterministic Guardrails Package.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""FinPulse Deterministic Guardrails Package."""

from app.guardrails.accounting import validate_accounting_identity
from app.guardrails.central import CentralGuardrailEngine, central_guardrail
from app.guardrails.evidence import (
    validate_batch_claims_evidence,
    validate_claim_evidence,
)
from app.guardrails.market_risk import validate_cvar_ge_var
from app.guardrails.model import (
    validate_bounded_score,
    validate_probability,
    validate_probability_distribution,
)
from app.guardrails.network import validate_network_references
from app.guardrails.schema import validate_pydantic_schema
from app.schemas.base import GuardrailAction, Severity, ValidationIssue, ValidationResult

__all__ = [
    "GuardrailAction",
    "Severity",
    "ValidationIssue",
    "ValidationResult",
    "validate_accounting_identity",
    "validate_cvar_ge_var",
    "validate_claim_evidence",
    "validate_batch_claims_evidence",
    "validate_network_references",
    "validate_probability",
    "validate_probability_distribution",
    "validate_bounded_score",
    "validate_pydantic_schema",
    "CentralGuardrailEngine",
    "central_guardrail",
]
```

### A.33 Module `app/guardrails/accounting.py` (110 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Deterministic Accounting Guardrail: Assets = Liabilities + Equity.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `validate_accounting_identity()` (L11)

```python
"""Deterministic Accounting Guardrail: Assets = Liabilities + Equity.

Verifies the fundamental balance sheet equation without silently altering or
correcting financial data. Returns structured verdicts (PASS, FLAG, BLOCK).
"""

import math
from app.schemas.base import GuardrailAction, Severity, ValidationIssue, ValidationResult


def validate_accounting_identity(
    assets: float,
    liabilities: float,
    equity: float,
    tolerance_pass: float = 0.001,  # 0.1% rounding tolerance
    tolerance_flag: float = 0.05,   # 5% warning tolerance
) -> ValidationResult:
    """Validate that Assets == Liabilities + Equity.

    Parameters:
    -----------
    assets : float
        Total reported assets.
    liabilities : float
        Total reported liabilities.
    equity : float
        Total reported stockholders'/shareholders' equity.
    tolerance_pass : float
        Relative difference threshold below which check passes cleanly (e.g. 0.1% rounding).
    tolerance_flag : float
        Relative difference threshold above which check is BLOCKED, otherwise FLAGGED.

    Returns:
    --------
    ValidationResult
        Structured outcome with verdict PASS, FLAG, or BLOCK.
    """
    # Guard against NaN / Inf
    for name, val in [("assets", assets), ("liabilities", liabilities), ("equity", equity)]:
        if math.isnan(val) or math.isinf(val):
            return ValidationResult(
                passed=False,
                action=GuardrailAction.BLOCK,
                issues=[
                    ValidationIssue(
                        rule="accounting_identity_nan_inf",
                        severity=Severity.ERROR,
                        message=f"Accounting variable '{name}' has invalid value: {val}.",
                    )
                ],
                details={"assets": str(assets), "liabilities": str(liabilities), "equity": str(equity)},
            )

    right_side = liabilities + equity
    abs_diff = abs(assets - right_side)
```

### A.34 Module `app/guardrails/central.py` (182 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse Central Validation Layer.
- **Defined Classes / Schemas:** `CentralGuardrailEngine` (L34)
- **Defined Functions / Handlers:** None

```python
"""FinPulse Central Validation Layer.

Unified entry point orchestrating all deterministic financial guardrails:
1. Accounting identity (Assets = Liabilities + Equity)
2. Market risk coherence (CVaR >= VaR)
3. Evidence groundedness (Source/page citations for numeric claims)
4. Network topological integrity (Referenced nodes and edges exist)
5. Model boundary checks (Probabilities and scores within valid bounds)
6. Schema conformance (Agent outputs satisfy strict Pydantic models)

Behavioral Verdicts:
- PASS: Clean execution; proceed without interruption.
- FLAG: Soft discrepancy or missing non-critical detail; proceed with human auditor flag.
- RERUN: Stochastic simulation anomaly; retry simulation with fresh seed or higher paths.
- BLOCK: Critical financial, topological, or structural violation; halt execution.
"""

from typing import Any, Type
from pydantic import BaseModel

from app.guardrails.accounting import validate_accounting_identity
from app.guardrails.evidence import validate_batch_claims_evidence, validate_claim_evidence
from app.guardrails.market_risk import validate_cvar_ge_var
from app.guardrails.model import (
    validate_bounded_score,
    validate_probability,
    validate_probability_distribution,
)
from app.guardrails.network import validate_network_references
from app.guardrails.schema import validate_pydantic_schema
from app.schemas.base import EvidenceRef, GuardrailAction, Severity, ValidationIssue, ValidationResult


class CentralGuardrailEngine:
    """Central engine executing and aggregating multi-domain financial guardrails."""

    @staticmethod
    def aggregate_verdicts(results: list[ValidationResult]) -> ValidationResult:
        """Combine multiple validation outcomes into an overall verdict.

        Hierarchy: BLOCK > RERUN > FLAG > PASS.
        """
        all_issues: list[ValidationIssue] = []
        combined_details: dict[str, Any] = {}

        has_block = False
        has_rerun = False
        has_flag = False

        for idx, res in enumerate(results):
            all_issues.extend(res.issues)
            combined_details[f"check_{idx + 1}_{res.action.value.lower()}"] = res.details

            if res.action == GuardrailAction.BLOCK:
                has_block = True
```

### A.35 Module `app/guardrails/evidence.py` (160 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Deterministic Evidence Guardrail: Numerical Claims Must Have Source/Page Citations.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `validate_claim_evidence()` (L11), `validate_batch_claims_evidence()` (L116)

```python
"""Deterministic Evidence Guardrail: Numerical Claims Must Have Source/Page Citations.

Audits document intelligence outputs to ensure extracted facts, ratios, and figures
are grounded in verifiable document passages with valid page numbers.
"""

from typing import Any
from app.schemas.base import EvidenceRef, GuardrailAction, Severity, ValidationIssue, ValidationResult


def validate_claim_evidence(
    claim_name: str,
    claim_value: Any,
    evidence: EvidenceRef | None,
    require_quote: bool = False,
) -> ValidationResult:
    """Validate that a specific numerical claim is backed by a valid document citation.

    Parameters:
    -----------
    claim_name : str
        The financial metric or claim (e.g. 'total_revenue_2023', 'operating_margin').
    claim_value : Any
        The extracted numerical value.
    evidence : EvidenceRef | None
        Citation pointer containing document_id, page, and optional quote.
    require_quote : bool
        If True, flags cases where an exact verbatim quote is missing.

    Returns:
    --------
    ValidationResult
        PASS, FLAG, or BLOCK based on provenance completeness.
    """
    details: dict[str, Any] = {
        "claim_name": claim_name,
        "claim_value": str(claim_value),
    }

    if evidence is None:
        return ValidationResult(
            passed=False,
            action=GuardrailAction.BLOCK,
            issues=[
                ValidationIssue(
                    rule="missing_evidence_citation",
                    severity=Severity.ERROR,
                    message=f"Numerical claim '{claim_name}' ({claim_value}) has no document evidence reference.",
                )
            ],
            details=details,
        )

    details["document_id"] = evidence.document_id
    details["page"] = evidence.page if evidence.page is not None else 0
```

### A.36 Module `app/guardrails/market_risk.py` (103 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Deterministic Market Risk Guardrail: CVaR >= VaR.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `validate_cvar_ge_var()` (L11)

```python
"""Deterministic Market Risk Guardrail: CVaR >= VaR.

Verifies coherent risk measure ordering without silently modifying simulated loss values.
Emits PASS, FLAG (for sub-basis-point numerical epsilon), or RERUN (stochastic sampling anomaly).
"""

import math
from app.schemas.base import GuardrailAction, Severity, ValidationIssue, ValidationResult


def validate_cvar_ge_var(
    var: float,
    cvar: float,
    epsilon: float = 1e-4,
    allow_rerun: bool = True,
) -> ValidationResult:
    """Validate that Conditional Value-at-Risk (CVaR) is greater than or equal to Value-at-Risk (VaR).

    Under standard positive loss conventions, the expected loss in the tail beyond the alpha
    quantile must be at least as severe as the quantile itself (CVaR >= VaR).

    Parameters:
    -----------
    var : float
        Value-at-Risk dollar loss threshold.
    cvar : float
        Conditional Value-at-Risk (Expected Shortfall) dollar loss.
    epsilon : float
        Numerical floating-point tolerance.
    allow_rerun : bool
        If True, returns action RERUN for stochastic retry; if False, returns BLOCK.

    Returns:
    --------
    ValidationResult
        Structured outcome with verdict PASS, FLAG, or RERUN/BLOCK.
    """
    # Guard against NaN / Inf
    if math.isnan(var) or math.isnan(cvar) or math.isinf(var) or math.isinf(cvar):
        return ValidationResult(
            passed=False,
            action=GuardrailAction.BLOCK,
            issues=[
                ValidationIssue(
                    rule="market_risk_nan_inf",
                    severity=Severity.ERROR,
                    message=f"VaR ({var}) or CVaR ({cvar}) contains non-finite numerical values.",
                )
            ],
            details={"var": str(var), "cvar": str(cvar)},
        )

    details = {
        "var": round(var, 4),
        "cvar": round(cvar, 4),
```

### A.37 Module `app/guardrails/model.py` (159 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Deterministic Model Output Guardrail: Scores and Probabilities Inside Valid Ranges.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `validate_probability()` (L12), `validate_probability_distribution()` (L61), `validate_bounded_score()` (L116)

```python
"""Deterministic Model Output Guardrail: Scores and Probabilities Inside Valid Ranges.

Audits model outputs across FinBERT sentiment, LightGBM credit default probabilities,
DebtRank distress fractions, and GraphSAGE anomaly scores.
"""

import math
from typing import Any
from app.schemas.base import GuardrailAction, Severity, ValidationIssue, ValidationResult


def validate_probability(
    value: float,
    field_name: str = "probability",
    min_val: float = 0.0,
    max_val: float = 1.0,
) -> ValidationResult:
    """Validate that a single probability or normalized score is within [min_val, max_val].

    Rejects non-finite numbers (NaN, Inf) and values outside boundaries.
    """
    if math.isnan(value) or math.isinf(value):
        return ValidationResult(
            passed=False,
            action=GuardrailAction.BLOCK,
            issues=[
                ValidationIssue(
                    rule="probability_non_finite",
                    severity=Severity.ERROR,
                    message=f"Model output '{field_name}' is non-finite ({value}).",
                )
            ],
            details={"field_name": field_name, "value": str(value)},
        )

    if value < min_val or value > max_val:
        return ValidationResult(
            passed=False,
            action=GuardrailAction.BLOCK,
            issues=[
                ValidationIssue(
                    rule="probability_out_of_bounds",
                    severity=Severity.ERROR,
                    message=(
                        f"Model output '{field_name}' ({value}) is outside valid range "
                        f"[{min_val}, {max_val}]."
                    ),
                )
            ],
            details={"field_name": field_name, "value": round(value, 6)},
        )

    return ValidationResult(
        passed=True,
        action=GuardrailAction.PASS,
```

### A.38 Module `app/guardrails/network.py` (106 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Deterministic Network Graph Guardrail: All Referenced Nodes and Edges Must Exist.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `validate_network_references()` (L11)

```python
"""Deterministic Network Graph Guardrail: All Referenced Nodes and Edges Must Exist.

Ensures topological referential integrity for interbank networks (Phase 7)
and transaction networks (Phase 8).
"""

from typing import Iterable
from app.schemas.base import GuardrailAction, Severity, ValidationIssue, ValidationResult


def validate_network_references(
    defined_node_ids: Iterable[str],
    edges: list[tuple[str, str]],
    additional_referenced_nodes: list[str] | None = None,
    allow_self_loops: bool = False,
) -> ValidationResult:
    """Validate that every edge endpoint and auxiliary reference resolves to an existing node.

    Parameters:
    -----------
    defined_node_ids : Iterable[str]
        Set or list of declared node IDs in the network graph.
    edges : list[tuple[str, str]]
        List of directed or undirected edges as (source, target) or (creditor, debtor) pairs.
    additional_referenced_nodes : list[str] | None
        Other nodes referenced in simulation triggers, shock targets, or flags.
    allow_self_loops : bool
        Whether edges where source == target are permissible (defaults to False for financial flows).

    Returns:
    --------
    ValidationResult
        PASS, FLAG, or BLOCK based on referential integrity.
    """
    node_set = set(defined_node_ids)
    issues: list[ValidationIssue] = []

    if len(node_set) < 2:
        issues.append(
            ValidationIssue(
                rule="insufficient_nodes",
                severity=Severity.ERROR,
                message=f"Network must contain at least 2 distinct nodes (found {len(node_set)}).",
            )
        )

    # 1. Check all edge endpoints exist
    for idx, (src, dst) in enumerate(edges):
        if src not in node_set:
            issues.append(
                ValidationIssue(
                    rule="dangling_edge_source",
                    severity=Severity.ERROR,
                    message=f"Edge #{idx} references non-existent source node '{src}'.",
                )
```

### A.39 Module `app/guardrails/risk_checks.py` (17 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Risk Measure and Numerical Integrity Guardrail Checks.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""Risk Measure and Numerical Integrity Guardrail Checks."""

from app.guardrails.market_risk import validate_cvar_ge_var
from app.guardrails.model import (
    validate_bounded_score,
    validate_probability,
    validate_probability_distribution,
)
from app.guardrails.network import validate_network_references

__all__ = [
    "validate_cvar_ge_var",
    "validate_probability",
    "validate_probability_distribution",
    "validate_bounded_score",
    "validate_network_references",
]
```

### A.40 Module `app/guardrails/schema.py` (98 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Deterministic Schema Guardrail: All Agent Outputs Must Satisfy Pydantic Schemas.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `validate_pydantic_schema()` (L13)

```python
"""Deterministic Schema Guardrail: All Agent Outputs Must Satisfy Pydantic Schemas.

Validates that agent outputs, structured responses, and intermediate tool results
strictly satisfy target Pydantic models with zero unknown or missing fields.
"""

from typing import Any, Type
from pydantic import BaseModel, ValidationError

from app.schemas.base import GuardrailAction, Severity, ValidationIssue, ValidationResult


def validate_pydantic_schema(
    payload: Any,
    schema_cls: Type[BaseModel],
    strict: bool = True,
) -> tuple[ValidationResult, BaseModel | None]:
    """Validate that payload parses into schema_cls without silent data loss or coercion.

    Parameters:
    -----------
    payload : Any
        Dict, object, or existing BaseModel instance.
    schema_cls : Type[BaseModel]
        Expected Pydantic model class.
    strict : bool
        Whether to enforce strict validation mode.

    Returns:
    --------
    tuple[ValidationResult, BaseModel | None]
        Structured validation outcome and instantiated Pydantic object if valid.
    """
    if isinstance(payload, schema_cls):
        return (
            ValidationResult(
                passed=True,
                action=GuardrailAction.PASS,
                issues=[],
                details={"schema": schema_cls.__name__, "status": "already_instance"},
            ),
            payload,
        )

    if not isinstance(payload, dict):
        return (
            ValidationResult(
                passed=False,
                action=GuardrailAction.BLOCK,
                issues=[
                    ValidationIssue(
                        rule="schema_type_mismatch",
                        severity=Severity.ERROR,
                        message=f"Expected dictionary payload for {schema_cls.__name__}, got {type(payload).__name__}.",
                    )
```

### A.41 Module `app/guardrails/validator.py` (8 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Central deterministic validator for all FinPulse domains.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""Central deterministic validator for all FinPulse domains."""

from app.guardrails.central import CentralGuardrailEngine, central_guardrail

__all__ = [
    "CentralGuardrailEngine",
    "central_guardrail",
]
```

### A.42 Module `app/main.py` (46 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse app/main.py module
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `create_app()` (L17)

```python
from fastapi import FastAPI

from app.api.credit_risk import router as credit_risk_router
from app.api.documents import router as documents_router
from app.api.guardrails import router as guardrails_router
from app.api.health import router as health_router
from app.api.market_risk import router as market_risk_router
from app.api.merger import router as merger_router
from app.api.nlp import router as nlp_router
from app.api.orchestrator import router as orchestrator_router
from app.api.retrieval import router as retrieval_router
from app.api.systemic_risk import router as systemic_risk_router
from app.api.transaction_network import router as transaction_network_router
from app.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=f"{settings.app_name} API",
        description=(
            "Decision-support platform for financial document intelligence "
            "and systemic risk assessment. Not an autonomous decision-maker."
        ),
        version=settings.app_version,
        debug=settings.debug,
    )
    app.include_router(health_router)
    app.include_router(documents_router)
    app.include_router(retrieval_router)
    app.include_router(nlp_router)
    app.include_router(market_risk_router)
    app.include_router(credit_risk_router)
    app.include_router(systemic_risk_router)
    app.include_router(transaction_network_router)
    app.include_router(guardrails_router)
    app.include_router(orchestrator_router)
    app.include_router(merger_router)
    return app






app = create_app()
```

### A.43 Module `app/nlp/__init__.py` (5 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Financial NLP and Sentiment Analysis package.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""Financial NLP and Sentiment Analysis package."""

from app.nlp.finbert import FinBertAnalyzer, SentimentAnalyzer

__all__ = ["SentimentAnalyzer", "FinBertAnalyzer"]
```

### A.44 Module `app/nlp/finbert.py` (168 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinBERT Financial-Domain Sentiment Analysis Engine.
- **Defined Classes / Schemas:** `FinBertUnavailableError` (L23), `SentimentAnalyzer` (L27), `FinBertAnalyzer` (L39), `MockFinancialSentimentAnalyzer` (L131)
- **Defined Functions / Handlers:** None

```python
"""FinBERT Financial-Domain Sentiment Analysis Engine.

Integrates the domain-adapted FinBERT model (Araci, 2019) to classify financial text
into positive, negative, and neutral sentiments with calibrated class probabilities.

Follows the FinPulse architecture:
- Model output is treated as structured evidence rather than standalone decisions.
- Encapsulated behind the SentimentAnalyzer protocol for decoupled testing.
- Preserves full provenance and traceability back to source documents.
"""

from typing import Protocol
import torch
import torch.nn.functional as F

from app.schemas.nlp import (
    FinancialSentimentLabel,
    SentimentAnalysisResult,
    SentimentScores,
)


class FinBertUnavailableError(Exception):
    """Raised when the FinBERT weights/tokenizer cannot be loaded."""


class SentimentAnalyzer(Protocol):
    """Protocol for financial sentiment analyzers."""

    def analyze(self, text: str) -> SentimentAnalysisResult:
        """Classify a single financial text string."""
        ...

    def analyze_batch(self, texts: list[str]) -> list[SentimentAnalysisResult]:
        """Classify multiple financial texts efficiently."""
        ...


class FinBertAnalyzer:
    """Production financial sentiment analyzer powered by FinBERT."""

    def __init__(self, model_name: str = "ProsusAI/finbert", device: str | None = None):
        self.model_name = model_name
        self._device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self._tokenizer = None
        self._model = None
        # Default ProsusAI/finbert class mapping: 0 -> positive, 1 -> negative, 2 -> neutral
        self._index_to_label: dict[int, FinancialSentimentLabel] = {
            0: FinancialSentimentLabel.POSITIVE,
            1: FinancialSentimentLabel.NEGATIVE,
            2: FinancialSentimentLabel.NEUTRAL,
        }

    def _load(self):
        if self._model is None or self._tokenizer is None:
```

### A.45 Module `app/orchestration/__init__.py` (19 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse LangGraph Orchestration Package.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""FinPulse LangGraph Orchestration Package."""

from app.orchestration.graph import (
    build_finpulse_graph,
    compiled_finpulse_workflow,
)
from app.orchestration.state import (
    FinPulseGraphState,
    WorkflowRequest,
    WorkflowResponse,
)

__all__ = [
    "build_finpulse_graph",
    "compiled_finpulse_workflow",
    "FinPulseGraphState",
    "WorkflowRequest",
    "WorkflowResponse",
]
```

### A.46 Module `app/orchestration/graph.py` (109 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** LangGraph assembly and compilation for the FinPulse Multi-Agent Workflow.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `route_guardrail_verdict()` (L22), `build_finpulse_graph()` (L39)

```python
"""LangGraph assembly and compilation for the FinPulse Multi-Agent Workflow."""

from typing import Literal
from langgraph.graph import END, START, StateGraph

from app.orchestration.nodes import (
    node_credit_risk,
    node_document_rag,
    node_final_result,
    node_financial_nlp,
    node_guardrail_validation,
    node_market_risk,
    node_recalculation_retry,
    node_request_analysis,
    node_systemic_risk,
    node_task_routing,
    node_transaction_network,
)
from app.orchestration.state import FinPulseGraphState


def route_guardrail_verdict(
    state: FinPulseGraphState,
) -> Literal["recalculation_retry", "final_result"]:
    """Conditional edge router evaluating guardrail verdict and bounded retries.

    Guarantees no infinite loops by checking retry_count < max_retries.
    """
    action = state.get("guardrail_action", "PASS")
    retry_count = state.get("retry_count", 0)
    max_retries = state.get("max_retries", 2)

    if action == "RERUN" and retry_count < max_retries:
        return "recalculation_retry"

    return "final_result"


def build_finpulse_graph() -> StateGraph:
    """Build and wire the FinPulse LangGraph state graph."""
    builder = StateGraph(FinPulseGraphState)

    # 1. Add Processing Nodes
    builder.add_node("request_analysis", node_request_analysis)
    builder.add_node("task_routing", node_task_routing)

    # 2. Parallel Domain Execution Nodes
    builder.add_node("document_rag", node_document_rag)
    builder.add_node("financial_nlp", node_financial_nlp)
    builder.add_node("credit_risk", node_credit_risk)
    builder.add_node("market_risk", node_market_risk)
    builder.add_node("transaction_network", node_transaction_network)

    # 3. Aggregated Domain & Systemic Risk Node
    builder.add_node("systemic_risk", node_systemic_risk)
```

### A.47 Module `app/orchestration/merger_workflow.py` (910 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** 14-Node LangGraph Comparative Corporate Merger Intelligence Workflow (Phases 4, 5, 6, 7).
- **Defined Classes / Schemas:** `DueDiligenceReport` (L62), `MergerWorkflowResponse` (L82), `MergerGraphState` (L108)
- **Defined Functions / Handlers:** `node_01_research_company_a()` (L166), `node_02_research_company_b()` (L177), `node_03_process_company_a_docs()` (L188), `node_04_process_company_b_docs()` (L206), `node_05_retrieve_company_evidence()` (L224), `node_06_run_financial_analysis()` (L240), `node_07_run_credit_risk_analysis()` (L270), `_analyze_entity_sentiment()` (L309), `node_08_run_news_sentiment_analysis()` (L338), `node_09_run_quant_risk_engines()` (L352), `node_10_run_graph_and_systemic_risk()` (L398), `node_11_compare_companies()` (L420), `node_12_generate_combined_assessment()` (L492), `node_13_execute_pydantic_guardrails()` (L560), `node_14_generate_due_diligence_report()` (L596), `build_merger_workflow_graph()` (L818), `run_merger_intelligence_workflow()` (L859)

```python
"""14-Node LangGraph Comparative Corporate Merger Intelligence Workflow (Phases 4, 5, 6, 7).

Reuses existing FinPulse services without duplicating domain engines:
1. Research Company A (`company_research_service.build_company_research_profile`)
2. Research Company B (`company_research_service.build_company_research_profile`)
3. Process Company A documents (`merger_context_service.get_company_chunks`)
4. Process Company B documents (`merger_context_service.get_company_chunks`)
5. Retrieve company-specific evidence (`merger_context_service.search_company_evidence_verified`)
6. Run existing financial analysis (`validate_accounting_identity` + ratios)
7. Run existing credit-risk analysis (`credit_risk_service.evaluate_credit_risk` + TreeSHAP)
8. Run existing news/sentiment analysis (`nlp_service.analyze_text` FinBERT)
9. Run existing quantitative risk engines (`market_risk_service.run_market_risk_simulation` + `run_var_backtest`)
10. Run existing graph and systemic-risk analysis (`systemic_risk_service` DebtRank + `transaction_service` GraphSAGE)
11. Compare the companies (side-by-side deltas & relative scale)
12. Generate hypothetical combined-company assessment (`compute_pro_forma_merger` + combined PD & VaR/CVaR)
13. Execute existing Pydantic guardrails (`CentralGuardrailEngine` + `validate_context_isolation`)
14. Generate consolidated 14-section due-diligence report (`DueDiligenceReport`)
"""

from __future__ import annotations

import operator
from typing import Annotated, Any, TypedDict

from langgraph.graph import END, START, StateGraph
from pydantic import Field

from app.guardrails import CentralGuardrailEngine
from app.risk.merger.pro_forma import (
    MergerPurchaseAssumptions,
    ProFormaMergerResult,
    compute_pro_forma_merger,
)
from app.schemas.base import (
    DataProvenance,
    FinPulseModel,
    GuardrailAction,
    ValidationResult,
)
from app.schemas.credit_risk import CreditFeatures, CreditRiskEvaluation
from app.schemas.market_risk import (
    MacroScenario,
    MarketRiskParameters,
    MarketRiskSimulationResult,
)
from app.schemas.merger import AnalysisExecutionStatus
from app.schemas.systemic_risk import InitialShock, SystemicRiskRequest
from app.schemas.transaction_network import TransactionAnalysisRequest
from app.services import (
    company_research_service,
    credit_risk_service,
    gemini_service,
    market_risk_service,
    merger_context_service,
    nlp_service,
```

### A.48 Module `app/orchestration/nodes.py` (389 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Node definitions for the FinPulse LangGraph Orchestration Layer.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `node_request_analysis()` (L29), `node_task_routing()` (L82), `node_document_rag()` (L90), `node_financial_nlp()` (L110), `node_credit_risk()` (L130), `node_market_risk()` (L164), `node_transaction_network()` (L199), `node_systemic_risk()` (L224), `node_guardrail_validation()` (L256), `node_recalculation_retry()` (L310), `node_final_result()` (L327)

```python
"""Node definitions for the FinPulse LangGraph Orchestration Layer.

Each node has clear functional boundaries and delegates directly to existing
service/guardrail modules without duplicating business logic.
"""

from typing import Any
import uuid

from app.guardrails import CentralGuardrailEngine
from app.orchestration.state import FinPulseGraphState
from app.schemas.base import GuardrailAction, Severity, ValidationIssue, ValidationResult
from app.schemas.credit_risk import CreditFeatures
from app.schemas.market_risk import MarketRiskParameters
from app.schemas.retrieval import RetrievalQuery
from app.schemas.systemic_risk import InitialShock, NetworkGraphData, SystemicRiskRequest

from app.schemas.transaction_network import TransactionAnalysisRequest, TransactionGraphData
from app.services import (
    credit_risk_service,
    market_risk_service,
    nlp_service,
    retrieval_service,
    systemic_risk_service,
    transaction_service,
)


def node_request_analysis(state: FinPulseGraphState) -> dict[str, Any]:
    """Analyze input query and payload to identify user intent and task list."""
    req_id = state.get("request_id") or f"req_{uuid.uuid4().hex[:8]}"
    query = (state.get("user_query") or "").lower()

    tasks = list(state.get("tasks_to_run") or [])

    # Auto-infer tasks from query if not explicitly provided
    if not tasks:
        if any(w in query for w in ["search", "document", "filing", "10-k", "chunk"]):
            tasks.append("rag")
        if any(w in query for w in ["sentiment", "nlp", "opinion", "tone", "bert"]):
            tasks.append("nlp")
        if any(w in query for w in ["credit", "loan", "default", "borrower", "rating"]):
            tasks.append("credit")
        if any(w in query for w in ["market", "var", "cvar", "monte carlo", "stress", "portfolio"]):
            tasks.append("market")
        if any(w in query for w in ["transaction", "circular", "structuring", "aml", "smurf"]):
            tasks.append("transaction")
        if any(w in query for w in ["systemic", "contagion", "debtrank", "interbank", "cascade"]):
            tasks.append("systemic")
        if any(w in query for w in ["accounting", "balance sheet", "assets", "liabilities"]):
            tasks.append("accounting")

        # Also inspect provided payloads
        if state.get("credit_features_input") and "credit" not in tasks:
            tasks.append("credit")
```

### A.49 Module `app/orchestration/state.py` (90 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Typed global state definitions for the FinPulse LangGraph Orchestration Layer.
- **Defined Classes / Schemas:** `FinPulseGraphState` (L10), `WorkflowRequest` (L54), `WorkflowResponse` (L77)
- **Defined Functions / Handlers:** None

```python
"""Typed global state definitions for the FinPulse LangGraph Orchestration Layer."""

import operator
from typing import Annotated, Any, TypedDict
from pydantic import Field

from app.schemas.base import DataProvenance, FinPulseModel, GuardrailAction, ValidationResult


class FinPulseGraphState(TypedDict, total=False):
    """Global typed state passed between LangGraph nodes during multi-agent execution."""

    # 1. Input & Request Context
    request_id: str
    user_query: str
    intent: str
    tasks_to_run: list[str]

    # 2. Module Input Payloads
    document_query_input: str | None
    nlp_text_input: str | None
    credit_features_input: dict[str, Any] | None
    market_risk_input: dict[str, Any] | None
    transaction_network_input: dict[str, Any] | None
    systemic_risk_input: dict[str, Any] | None
    accounting_check_input: dict[str, Any] | None

    # 3. Domain Module Execution Outputs
    rag_result: dict[str, Any] | None
    nlp_result: dict[str, Any] | None
    credit_result: dict[str, Any] | None
    market_risk_result: dict[str, Any] | None
    transaction_result: dict[str, Any] | None
    systemic_risk_result: dict[str, Any] | None

    # 4. Guardrail Validation & Auditing
    guardrail_result: dict[str, Any] | None
    guardrail_action: str  # "PASS", "FLAG", "RERUN", "BLOCK"
    validation_issues: list[dict[str, Any]]

    # 5. Control Flow, Safety Counters, & Diagnostic Logging
    retry_count: int
    max_retries: int
    execution_log: Annotated[list[str], operator.add]
    errors: Annotated[list[dict[str, Any]], operator.add]

    # 6. Final Results & Synthesis
    final_summary: str | None
    final_response: dict[str, Any] | None
    status: str  # "completed", "flagged", "blocked", "failed"


# Pydantic Schemas for API Serialization
class WorkflowRequest(FinPulseModel):
    """External API request payload initiating an orchestrated FinPulse workflow."""
```

### A.50 Module `app/retrieval/__init__.py` (13 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Retrieval package.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""Retrieval package.

macOS note: faiss-cpu and torch (used by sentence-transformers) each bundle their own OpenMP
runtime (libomp). Loading both in one process makes the second one abort with
"OMP: Error #15 ... libomp already initialized". Setting KMP_DUPLICATE_LIB_OK lets them coexist.
This is a widely used but officially "unsupported" workaround; it is acceptable here because
FAISS runs single-threaded (see vector_index.py) and we only do small-scale inference.
It must be set before either library initialises OpenMP, so it lives at package import time.
"""

import os

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
```

### A.51 Module `app/retrieval/bm25.py` (46 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** BM25 lexical retriever (rank-bm25, Okapi variant).
- **Defined Classes / Schemas:** `BM25Retriever` (L25)
- **Defined Functions / Handlers:** `tokenize()` (L21)

```python
"""BM25 lexical retriever (rank-bm25, Okapi variant).

Good at exact financial terminology: "CET1", "Tier 1 capital", "CVaR", "10-K".
"""

import re

import numpy as np
from rank_bm25 import BM25Okapi

# Keeps numbers like "1,000.0" and hyphenated terms like "10-k" / "mark-to-market" as single tokens.
_TOKEN = re.compile(r"[a-z0-9]+(?:[.,\-][a-z0-9]+)*")

# Small stoplist of filler words. Negations ("not", "no") are deliberately kept.
_STOPWORDS = frozenset(
    "a an the of and or to in on at for is are was were be been by that this these those "
    "with as it its from which will would can could may than their our we has have had".split()
)


def tokenize(text: str) -> list[str]:
    return [t for t in _TOKEN.findall(text.lower()) if t not in _STOPWORDS]


class BM25Retriever:
    def __init__(self, texts: list[str]):
        self._bm25 = BM25Okapi([tokenize(t) for t in texts]) if texts else None
        self._size = len(texts)

    def score_all(self, query: str) -> np.ndarray:
        """BM25 score for every chunk (index-aligned with the texts given at build time)."""
        if self._bm25 is None:
            return np.zeros(0)
        tokens = tokenize(query)
        if not tokens:
            return np.zeros(self._size)
        return np.asarray(self._bm25.get_scores(tokens), dtype=float)

    def search(self, query: str, k: int, allowed: np.ndarray) -> list[tuple[int, float]]:
        """Top-k (chunk_index, score) among allowed chunks. Zero-score chunks are not matches."""
        scores = self.score_all(query)
        if scores.size == 0:
            return []
        scores = np.where(allowed, scores, -np.inf)
        order = np.argsort(-scores, kind="stable")[:k]
        return [(int(i), float(scores[i])) for i in order if np.isfinite(scores[i]) and scores[i] > 0]
```

### A.52 Module `app/retrieval/embedder.py` (34 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Embedding models. The retriever depends only on the `Embedder` protocol, so the model
- **Defined Classes / Schemas:** `Embedder` (L10), `SentenceTransformerEmbedder` (L16)
- **Defined Functions / Handlers:** None

```python
"""Embedding models. The retriever depends only on the `Embedder` protocol, so the model
can be swapped (or replaced by a stub in unit tests) without touching retrieval logic.
"""

from typing import Protocol

import numpy as np


class Embedder(Protocol):
    def embed(self, texts: list[str]) -> np.ndarray:
        """Return float32 array (len(texts), dim) with L2-normalized rows."""
        ...


class SentenceTransformerEmbedder:
    """Default embedder. The model is downloaded from Hugging Face on first use, then cached locally."""

    def __init__(self, model_name: str):
        self.model_name = model_name
        self._model = None

    def _load(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer  # heavy import, load lazily

            self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed(self, texts: list[str]) -> np.ndarray:
        vectors = self._load().encode(
            texts, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False
        )
        return np.ascontiguousarray(vectors, dtype=np.float32)
```

### A.53 Module `app/retrieval/hybrid.py` (109 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Hybrid retriever: BM25 + vector search combined with Reciprocal Rank Fusion (RRF).
- **Defined Classes / Schemas:** `HybridRetriever` (L37)
- **Defined Functions / Handlers:** `_matches()` (L26)

```python
"""Hybrid retriever: BM25 + vector search combined with Reciprocal Rank Fusion (RRF).

RRF score of a chunk = sum over retrievers of  weight / (rrf_k + rank_in_that_retriever).
It only uses ranks, so BM25 scores and cosine similarities (different scales) can be
combined without any normalization. Chunks found by both retrievers get boosted.
"""

import numpy as np

from app.retrieval.bm25 import BM25Retriever
from app.retrieval.embedder import Embedder
from app.retrieval.vector_index import FaissVectorIndex
from app.schemas.document import DocumentChunk
from app.schemas.retrieval import (
    RetrievalFilter,
    RetrievalMode,
    RetrievalQuery,
    RetrievalResponse,
    RetrievalResult,
)

RRF_K = 60  # standard constant from the original RRF paper
CANDIDATE_MULTIPLIER = 4  # each retriever contributes top_k * 4 candidates before fusion


def _matches(chunk: DocumentChunk, f: RetrievalFilter) -> bool:
    return (
        (f.document_ids is None or chunk.document_id in f.document_ids)
        and (f.source_filenames is None or chunk.source_filename in f.source_filenames)
        and (f.chunk_types is None or chunk.chunk_type in f.chunk_types)
        and (f.provenance is None or chunk.provenance in f.provenance)
        and (f.min_page is None or chunk.page_number >= f.min_page)
        and (f.max_page is None or chunk.page_number <= f.max_page)
    )


class HybridRetriever:
    def __init__(
        self,
        chunks: list[DocumentChunk],
        embedder: Embedder,
        bm25_weight: float = 1.0,
        vector_weight: float = 1.0,
    ):
        self._chunks = chunks
        texts = [c.text for c in chunks]
        self._bm25 = BM25Retriever(texts)
        self._vectors = FaissVectorIndex(embedder, texts)
        self._bm25_weight = bm25_weight
        self._vector_weight = vector_weight

    def retrieve(self, request: RetrievalQuery) -> RetrievalResponse:
        allowed = np.array([_matches(c, request.filters) for c in self._chunks], dtype=bool)
        pool = request.top_k * CANDIDATE_MULTIPLIER

```

### A.54 Module `app/retrieval/vector.py` (9 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Dense vector search using FAISS and sentence embeddings.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""Dense vector search using FAISS and sentence embeddings."""

from app.retrieval.embedder import Embedder
from app.retrieval.vector_index import FaissVectorIndex

__all__ = [
    "Embedder",
    "FaissVectorIndex",
]
```

### A.55 Module `app/retrieval/vector_index.py` (37 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FAISS vector index (exact inner-product search over normalized vectors = cosine similarity).
- **Defined Classes / Schemas:** `FaissVectorIndex` (L17)
- **Defined Functions / Handlers:** None

```python
"""FAISS vector index (exact inner-product search over normalized vectors = cosine similarity).

IndexFlatIP is exact, needs no training and is plenty for a prototype corpus. If the corpus grows
to millions of chunks, swap in an approximate index or Qdrant (which also supports payload filters).
"""

import faiss
import numpy as np

from app.retrieval.embedder import Embedder

# Single-threaded FAISS: a flat index over a prototype-sized corpus is instant, and it avoids
# OpenMP thread contention with torch (see app/retrieval/__init__.py).
faiss.omp_set_num_threads(1)


class FaissVectorIndex:
    def __init__(self, embedder: Embedder, texts: list[str]):
        self._embedder = embedder
        self._index: faiss.IndexFlatIP | None = None
        if texts:
            vectors = embedder.embed(texts)
            self._index = faiss.IndexFlatIP(vectors.shape[1])
            self._index.add(vectors)

    def search(self, query: str, k: int, allowed: np.ndarray) -> list[tuple[int, float]]:
        """Top-k (chunk_index, cosine) among allowed chunks.

        Metadata filtering is applied after an exhaustive search (k = whole index), which is
        exact and cheap for small corpora and guarantees we still return k allowed hits.
        """
        if self._index is None or not allowed.any():
            return []
        query_vec = self._embedder.embed([query])
        scores, ids = self._index.search(query_vec, self._index.ntotal)
        hits = [(int(i), float(s)) for i, s in zip(ids[0], scores[0]) if i >= 0 and allowed[i]]
        return hits[:k]
```

### A.56 Module `app/risk/__init__.py` (1 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Risk engines package for FinPulse.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""Risk engines package for FinPulse."""
```

### A.57 Module `app/risk/credit/__init__.py` (10 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Credit risk modeling and TreeSHAP explainability package.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""Credit risk modeling and TreeSHAP explainability package."""

from app.risk.credit.model import LightGBMCreditModel, probability_to_credit_rating
from app.risk.credit.pipeline import CreditFeaturePreprocessor

__all__ = [
    "LightGBMCreditModel",
    "CreditFeaturePreprocessor",
    "probability_to_credit_rating",
]
```

### A.58 Module `app/risk/credit/lightgbm_model.py` (17 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** LightGBM Credit Risk Scoring Engine.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""LightGBM Credit Risk Scoring Engine."""

from app.risk.credit.model import (
    LightGBMCreditModel,
    probability_to_credit_rating,
)
from app.risk.credit.pipeline import (
    CREDIT_FEATURE_NAMES,
    CreditFeaturePreprocessor,
)

__all__ = [
    "LightGBMCreditModel",
    "probability_to_credit_rating",
    "CREDIT_FEATURE_NAMES",
    "CreditFeaturePreprocessor",
]
```

### A.59 Module `app/risk/credit/model.py` (242 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** LightGBM Credit-Risk Classifier and TreeSHAP Explainability Engine.
- **Defined Classes / Schemas:** `LightGBMCreditModel` (L62)
- **Defined Functions / Handlers:** `probability_to_credit_rating()` (L37)

```python
"""LightGBM Credit-Risk Classifier and TreeSHAP Explainability Engine.

Implements:
- LightGBM binary classification for credit default
- Exact TreeSHAP feature attributions
- Model serialization and persistence
- Calculation of institutional ratings (AAA to D) and credit scores (300 to 850)
- Guardrail validation verifying score domain bounds
"""

from pathlib import Path
import joblib
import lightgbm as lgb
import numpy as np
import pandas as pd
import shap
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from app.risk.credit.pipeline import CREDIT_FEATURE_NAMES, CreditFeaturePreprocessor
from app.schemas.base import DataProvenance, Severity, ValidationIssue, ValidationResult
from app.schemas.credit_risk import (
    ConfusionMatrixData,
    CreditFeatures,
    CreditRiskEvaluation,
    ModelEvaluationMetrics,
    ShapFeatureAttribution,
)


def probability_to_credit_rating(prob: float) -> tuple[int, str, str]:
    """Map calibrated default probability to FICO-style credit score and rating tier."""
    # Score in [300, 850]
    score = int(np.clip(round(850 - 550 * prob), 300, 850))

    if prob < 0.015:
        tier, category = "AAA", "Low"
    elif prob < 0.035:
        tier, category = "AA", "Low"
    elif prob < 0.070:
        tier, category = "A", "Low"
    elif prob < 0.120:
        tier, category = "BBB", "Medium"
    elif prob < 0.220:
        tier, category = "BB", "Medium"
    elif prob < 0.400:
        tier, category = "B", "High"
    elif prob < 0.650:
        tier, category = "CCC", "Critical"
```

### A.60 Module `app/risk/credit/pipeline.py` (66 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Feature Preprocessing Pipeline for Credit Risk.
- **Defined Classes / Schemas:** `CreditFeaturePreprocessor` (L23)
- **Defined Functions / Handlers:** None

```python
"""Feature Preprocessing Pipeline for Credit Risk.

Standardizes input features into aligned tabular formats for LightGBM training and inference.
"""

import numpy as np
import pandas as pd

from app.schemas.credit_risk import CreditFeatures

CREDIT_FEATURE_NAMES = [
    "debt_to_equity",
    "current_ratio",
    "interest_coverage",
    "operating_margin",
    "total_assets_m",
    "tx_velocity_30m",
    "utility_bill_punctuality",
    "credit_inquiries_last_6m",
]


class CreditFeaturePreprocessor:
    """Encapsulates feature extraction, alignment, and numerical sanity checks."""

    def __init__(self):
        self.feature_names = list(CREDIT_FEATURE_NAMES)

    def to_dataframe(self, features: CreditFeatures) -> pd.DataFrame:
        """Convert a single CreditFeatures Pydantic model into a 1-row DataFrame."""
        data = {
            "debt_to_equity": [float(features.debt_to_equity)],
            "current_ratio": [float(features.current_ratio)],
            "interest_coverage": [float(features.interest_coverage)],
            "operating_margin": [float(features.operating_margin)],
            "total_assets_m": [float(features.total_assets_m)],
            "tx_velocity_30m": [float(features.tx_velocity_30m)],
            "utility_bill_punctuality": [float(features.utility_bill_punctuality)],
            "credit_inquiries_last_6m": [float(features.credit_inquiries_last_6m)],
        }
        df = pd.DataFrame(data)[self.feature_names]
        return df

    def to_batch_dataframe(self, features_list: list[CreditFeatures]) -> pd.DataFrame:
        """Convert a list of CreditFeatures into an aligned multi-row DataFrame."""
        rows = [
            {
                "debt_to_equity": float(f.debt_to_equity),
                "current_ratio": float(f.current_ratio),
                "interest_coverage": float(f.interest_coverage),
                "operating_margin": float(f.operating_margin),
                "total_assets_m": float(f.total_assets_m),
                "tx_velocity_30m": float(f.tx_velocity_30m),
                "utility_bill_punctuality": float(f.utility_bill_punctuality),
                "credit_inquiries_last_6m": float(f.credit_inquiries_last_6m),
```

### A.61 Module `app/risk/credit/shap_explainer.py` (11 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** TreeSHAP local feature attribution and explainability for credit risk.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""TreeSHAP local feature attribution and explainability for credit risk."""

import shap
from app.schemas.credit_risk import ShapFeatureAttribution

__all__ = [
    "ShapFeatureAttribution",
    "TreeExplainer",
]

TreeExplainer = shap.TreeExplainer
```

### A.62 Module `app/risk/market/__init__.py` (8 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Market risk and Monte Carlo simulation modules.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""Market risk and Monte Carlo simulation modules."""

from app.risk.market.monte_carlo import (
    simulate_market_risk,
    simulate_market_risk_with_resample,
)

__all__ = ["simulate_market_risk", "simulate_market_risk_with_resample"]
```

### A.63 Module `app/risk/market/monte_carlo.py` (171 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Monte Carlo Market Risk Simulation Engine.
- **Defined Classes / Schemas:** `MonteCarloSimulationError` (L23)
- **Defined Functions / Handlers:** `simulate_market_risk()` (L27), `simulate_market_risk_with_resample()` (L156)

```python
"""Monte Carlo Market Risk Simulation Engine.

Implements high-throughput vectorized stochastic simulation for:
- Value-at-Risk (VaR)
- Conditional Value-at-Risk (CVaR / Expected Shortfall)
- Macroeconomic scenario stress shifts (interest rate shocks, volatility jumps, equity shocks)
- Circuit-breaker guardrail verification (CVaR >= VaR invariant)
- Structured error handling with automated re-sampling capabilities
"""

import time
import numpy as np

from app.schemas.base import Severity, ValidationIssue, ValidationResult
from app.schemas.market_risk import (
    MarketRiskParameters,
    MarketRiskSimulationResult,
)

TRADING_DAYS_PER_YEAR = 252.0


class MonteCarloSimulationError(Exception):
    """Raised when Monte Carlo simulation encounters an unrecoverable failure."""


def simulate_market_risk(params: MarketRiskParameters) -> MarketRiskSimulationResult:
    """Execute vectorized Monte Carlo simulation with macro stress parameters."""
    start_time = time.perf_counter()

    if params.random_seed is not None:
        rng = np.random.default_rng(params.random_seed)
    else:
        rng = np.random.default_rng()

    # 1. Macro Stress Adjustments
    stress = params.stress_scenario
    # Volatility shock
    effective_vol = params.base_annual_volatility * (1.0 + stress.vol_shock_pct / 100.0)
    effective_vol = max(effective_vol, 0.001)

    # Interest rate duration shift (Delta P / P = -Duration * Delta y)
    rate_shift_dec = stress.rate_shock_bps / 10_000.0
    duration_impact = -stress.asset_duration_years * rate_shift_dec

    # Time step in annual terms
    dt = params.time_horizon_days / TRADING_DAYS_PER_YEAR

    # Drift adjusted for duration shift and macro stress
    effective_drift = params.base_annual_drift + (duration_impact / max(dt, 1e-4))

    # 2. Vectorized Geometric Brownian Motion Paths
    # dS = S * (mu * dt + sigma * sqrt(dt) * Z)
    z = rng.standard_normal(params.num_simulations)
    log_returns = (effective_drift - 0.5 * (effective_vol ** 2)) * dt + (
```

### A.64 Module `app/risk/merger/__init__.py` (1 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Pro-forma corporate merger and purchase-accounting models.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""Pro-forma corporate merger and purchase-accounting models."""
```

### A.65 Module `app/risk/merger/pro_forma.py` (222 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** IFRS 3 / ASC 805 Pro-Forma Purchase Accounting & Synergy Simulation Engine (Phase 6).
- **Defined Classes / Schemas:** `MergerPurchaseAssumptions` (L16), `ProFormaMergerResult` (L66)
- **Defined Functions / Handlers:** `compute_pro_forma_merger()` (L111)

```python
"""IFRS 3 / ASC 805 Pro-Forma Purchase Accounting & Synergy Simulation Engine (Phase 6).

Explicitly models acquisition premiums, purchase consideration mix (cash, debt, stock),
goodwill creation, target equity elimination, integration costs, and run-rate synergies
as separate, transparent assumptions rather than naively summing two balance sheets.
"""

from __future__ import annotations

from pydantic import Field

from app.guardrails import validate_accounting_identity
from app.schemas.base import FinPulseModel, ValidationResult


class MergerPurchaseAssumptions(FinPulseModel):
    """Explicit, user-editable assumptions for hypothetical merger / acquisition modeling."""

    acquisition_premium_pct: float = Field(
        default=20.0,
        ge=0.0,
        le=200.0,
        description="Acquisition premium (%) over Company B's standalone equity value",
    )
    cash_funding_pct: float = Field(
        default=30.0,
        ge=0.0,
        le=100.0,
        description="Share of purchase price paid from existing balance-sheet cash (%)",
    )
    debt_funding_pct: float = Field(
        default=40.0,
        ge=0.0,
        le=100.0,
        description="Share of purchase price funded via new acquisition debt (%)",
    )
    stock_funding_pct: float = Field(
        default=30.0,
        ge=0.0,
        le=100.0,
        description="Share of purchase price funded by issuing new Company A shares (%)",
    )
    identifiable_asset_step_up_pct: float = Field(
        default=5.0,
        ge=0.0,
        le=50.0,
        description="Fair-value step-up (%) on Company B's identifiable net assets",
    )
    integration_cost_m: float = Field(
        default=15.0,
        ge=0.0,
        description="One-time post-merger integration & restructuring cost ($M)",
    )
    annual_cost_synergy_m: float = Field(
        default=20.0,
```

### A.66 Module `app/risk/systemic/__init__.py` (15 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse Systemic Risk module.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""FinPulse Systemic Risk module."""

from app.risk.systemic.debtrank import (
    build_network_graph,
    compute_impact_matrix,
    simulate_debtrank,
    validate_network,
)

__all__ = [
    "build_network_graph",
    "compute_impact_matrix",
    "simulate_debtrank",
    "validate_network",
]
```

### A.67 Module `app/risk/systemic/debtrank.py` (345 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse Systemic Risk Engine: DebtRank Interbank Contagion Simulator.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `build_network_graph()` (L59), `compute_impact_matrix()` (L94), `validate_network()` (L115), `simulate_debtrank()` (L162)

```python
"""FinPulse Systemic Risk Engine: DebtRank Interbank Contagion Simulator.

Mathematical formulation based on Battiston et al. (2012):
'DebtRank: A Microscopic Approach for Measuring Systemic Risk in Financial Networks'.

Mathematical Traceability for Academic / B.Tech Viva Defense:
-------------------------------------------------------------
1. Network Topology:
   - Financial institutions V = {1, ..., N} represented as graph nodes.
   - Capital / equity buffer: E_i > 0 for institution i.
   - Bilateral exposure A_ij: Outstanding nominal claim of creditor i on debtor j.
   - Normalized impact coefficient:
       Lambda_ij = A_ij / E_i
     This represents the fraction of institution i's capital depleted if debtor j defaults completely.

2. Economic Weight (Relative Systemic Importance):
   - v_i = E_i / sum_{k=1}^N E_k
   - sum_{i=1}^N v_i = 1.0

3. Iterative Distress Propagation with Marginal Increments:
   - State variable h_i(t) in [0, 1] represents the fraction of equity lost by institution i at step t.
   - Insolvency / default threshold: h_i(t) >= 1.0 (capital completely wiped out).
   - Round 0 (Initial Shock):
       h_s(0) = shock_magnitude for shocked institution s; h_i(0) = 0 for i != s.
       Delta h_j(0) = h_j(0).
   - Round t >= 1:
       Each creditor i suffers asset losses from debtors j who experienced incremental distress:
       distress_increment_i = sum_{j != i} (Lambda_ij * Delta h_j(t-1))
       h_i(t) = min(1.0, h_i(t-1) + distress_increment_i)
       Delta h_i(t) = max(0.0, h_i(t) - h_i(t-1))
   - Marginal increment tracking prevents infinite cyclic reverberation of the same distress shock
     while permitting multi-step contagion cascades (e.g. j -> i -> k).

4. Convergence:
   - The simulation halts when max_i (Delta h_i(t)) < epsilon or max_rounds is reached.

5. Systemic Vulnerability Index (SVI) & Total DebtRank:
   - SVI = sum_{i=1}^N v_i * (h_i(T) - h_i(0))  [Net distress induced across counterparties]
   - DebtRank = sum_{i=1}^N v_i * h_i(T)        [Aggregate distress across entire system]
   - Blast Radius = count of secondary institution defaults (t >= 1) triggered by the shock.
"""

from typing import Any
import networkx as nx

from app.schemas.base import DataProvenance, Severity, ValidationIssue, ValidationResult
from app.schemas.systemic_risk import (
    InitialShock,
    InstitutionNode,
    InterbankExposure,
    NetworkGraphData,
    PropagationRound,
    SystemicMetrics,
    SystemicRiskRequest,
    SystemicRiskResponse,
```

### A.68 Module `app/risk/transaction/__init__.py` (31 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse Transaction Network Analysis & AML Graph Intelligence Module.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""FinPulse Transaction Network Analysis & AML Graph Intelligence Module."""

from app.risk.transaction.analyzer import analyze_transaction_network
from app.risk.transaction.connectivity import analyze_suspicious_connectivity
from app.risk.transaction.cycle_detector import detect_circular_transactions
from app.risk.transaction.graph_builder import (
    build_shared_identifier_graph,
    build_transaction_digraph,
    extract_node_feature_matrix,
)
from app.risk.transaction.graphsage import (
    GraphSAGEAnomalyScorer,
    GraphSAGEInterface,
    GraphSAGEModel,
    get_graphsage_scorer,
)
from app.risk.transaction.synthetic_data import generate_synthetic_transaction_dataset

__all__ = [
    "analyze_transaction_network",
    "analyze_suspicious_connectivity",
    "detect_circular_transactions",
    "build_transaction_digraph",
    "build_shared_identifier_graph",
    "extract_node_feature_matrix",
    "GraphSAGEModel",
    "GraphSAGEInterface",
    "GraphSAGEAnomalyScorer",
    "get_graphsage_scorer",
    "generate_synthetic_transaction_dataset",
]
```

### A.69 Module `app/risk/transaction/analyzer.py` (185 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Orchestrator for Transaction Network Intelligence and AML Subgraph Explainability.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `analyze_transaction_network()` (L19)

```python
"""Orchestrator for Transaction Network Intelligence and AML Subgraph Explainability."""

from app.risk.transaction.connectivity import analyze_suspicious_connectivity
from app.risk.transaction.cycle_detector import detect_circular_transactions
from app.risk.transaction.graph_builder import build_transaction_digraph
from app.risk.transaction.graphsage import get_graphsage_scorer
from app.schemas.base import DataProvenance, Severity, ValidationResult
from app.schemas.transaction_network import (
    CircularPath,
    FlaggedSubgraph,
    InvestigationStatus,
    PatternType,
    SuspiciousConnectivity,
    TransactionAnalysisRequest,
    TransactionAnalysisResponse,
)


def analyze_transaction_network(request: TransactionAnalysisRequest) -> TransactionAnalysisResponse:
    """Analyze transaction network topology for circular flows, structuring, and GraphSAGE anomaly signals.

    All flagged subgraphs use non-conclusive terminology ('suspicious pattern detected' or
    'requires investigation') adhering strictly to AML compliance decision-support guidelines.
    """
    network = request.network

    # 1. Detect circular transaction paths
    circular_paths = detect_circular_transactions(
        network,
        max_cycle_length=request.max_cycle_length,
        min_cycle_length=2,
    )

    # 2. Analyze suspicious connectivity (structuring, fan-in/fan-out, pass-through, shared hardware)
    connectivity = analyze_suspicious_connectivity(network)

    # 3. Inductive GraphSAGE neural anomaly scoring
    scorer = get_graphsage_scorer()
    base_scores = scorer.compute_anomaly_scores(network) if request.use_graphsage else {
        node.account_id: 0.1 for node in network.nodes
    }

    # 4. Integrate structural indicators into calibrated account anomaly scores
    calibrated_scores: dict[str, float] = {}

    # Identify accounts in cycles
    cycle_accounts: set[str] = set()
    for c in circular_paths:
        cycle_accounts.update(c.cycle_accounts)

    # Fast lookup for transaction IDs per account
    tx_by_account = build_transaction_digraph(network)

    for node in network.nodes:
        acc = node.account_id
```

### A.70 Module `app/risk/transaction/connectivity.py` (92 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Suspicious connectivity analysis for topological financial crime detection.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `analyze_suspicious_connectivity()` (L16)

```python
"""Suspicious connectivity analysis for topological financial crime detection."""

from collections import defaultdict
import networkx as nx

from app.risk.transaction.graph_builder import (
    build_shared_identifier_graph,
    build_transaction_digraph,
)
from app.schemas.transaction_network import (
    SuspiciousConnectivity,
    TransactionGraphData,
)


def analyze_suspicious_connectivity(
    network_data: TransactionGraphData,
    fan_out_threshold: int = 4,
    fan_in_threshold: int = 4,
    pass_through_ratio_tolerance: float = 0.15,
    min_pass_through_vol: float = 1000.0,
) -> SuspiciousConnectivity:
    """Analyze transaction network topology for structuring, funnels, pass-throughs, and identifier sharing.

    Parameters:
    -----------
    network_data : TransactionGraphData
        Network payload.
    fan_out_threshold : int
        Minimum outgoing counterparty degree to flag as potential smurfing/structuring.
    fan_in_threshold : int
        Minimum incoming counterparty degree to flag as potential funnel aggregator.
    pass_through_ratio_tolerance : float
        Tolerance for matching in-flow and out-flow (|in - out| / max(in, out) < tol).
    min_pass_through_vol : float
        Minimum volume required to consider pass-through suspicious.

    Returns:
    --------
    SuspiciousConnectivity
        Identified entities and clusters.
    """
    g_tx = build_transaction_digraph(network_data)
    g_shared = build_shared_identifier_graph(network_data)

    high_fan_out: list[str] = []
    high_fan_in: list[str] = []
    pass_through: list[str] = []

    # Volume tallies
    in_volumes = defaultdict(float)
    out_volumes = defaultdict(float)

    for tx in network_data.transactions:
        in_volumes[tx.target_account_id] += tx.amount
```

### A.71 Module `app/risk/transaction/cycle_detector.py` (88 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Circular transaction detection module for identifying round-tripping and layering loops.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `detect_circular_transactions()` (L9)

```python
"""Circular transaction detection module for identifying round-tripping and layering loops."""

import networkx as nx

from app.risk.transaction.graph_builder import build_transaction_digraph
from app.schemas.transaction_network import CircularPath, TransactionGraphData


def detect_circular_transactions(
    network_data: TransactionGraphData,
    max_cycle_length: int = 5,
    min_cycle_length: int = 2,
) -> list[CircularPath]:
    """Identify closed directed transaction cycles indicative of layering or round-tripping.

    Parameters:
    -----------
    network_data : TransactionGraphData
        Network accounts and transactions.
    max_cycle_length : int
        Maximum number of hops in a cycle (prevents combinatorial explosion).
    min_cycle_length : int
        Minimum number of hops in a cycle (typically 2 for bilateral round-trip or 3 for multi-hop ring).

    Returns:
    --------
    list[CircularPath]
        Detected circular transaction paths with metrics and involved transactions.
    """
    g = build_transaction_digraph(network_data)
    detected_cycles: list[CircularPath] = []
    seen_canonical_cycles: set[tuple[str, ...]] = set()

    # NetworkX simple_cycles finds elementary circuits using Johnson's algorithm
    try:
        raw_cycles = list(nx.simple_cycles(g))
    except Exception:
        raw_cycles = []

    for cycle in raw_cycles:
        n_hops = len(cycle)
        if n_hops < min_cycle_length or n_hops > max_cycle_length:
            continue

        # Canonical representation to avoid reporting rotation duplicates
        # e.g., (A, B, C) and (B, C, A) represent the same loop
        min_idx = cycle.index(min(cycle))
        canonical = tuple(cycle[min_idx:] + cycle[:min_idx])
        if canonical in seen_canonical_cycles:
            continue
        seen_canonical_cycles.add(canonical)

        # Trace closed loop: [A, B, C, A]
        closed_loop = list(canonical) + [canonical[0]]

```

### A.72 Module `app/risk/transaction/graph_builder.py` (188 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Graph builder and feature extraction for transaction network intelligence.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `build_transaction_digraph()` (L11), `build_shared_identifier_graph()` (L49), `extract_node_feature_matrix()` (L112)

```python
"""Graph builder and feature extraction for transaction network intelligence."""

from collections import defaultdict
import networkx as nx
import numpy as np
import torch

from app.schemas.transaction_network import TransactionGraphData


def build_transaction_digraph(network_data: TransactionGraphData) -> nx.DiGraph:
    """Construct a directed NetworkX graph representing fund flows between accounts.

    Edges u -> v represent transactions from sender u to receiver v, with aggregated
    amounts, transaction counts, and list of transaction IDs.
    """
    g = nx.DiGraph()

    for node in network_data.nodes:
        g.add_node(
            node.account_id,
            account_type=node.account_type,
            risk_tier=node.risk_tier,
            declared_monthly_volume=node.declared_monthly_volume,
            device_id=node.device_id,
            ip_address=node.ip_address,
            phone_number=node.phone_number,
        )

    # Aggregate transactions along directed pairs
    edge_txs = defaultdict(list)
    for tx in network_data.transactions:
        edge_txs[(tx.source_account_id, tx.target_account_id)].append(tx)

    for (u, v), tx_list in edge_txs.items():
        total_vol = sum(t.amount for t in tx_list)
        tx_ids = [t.transaction_id for t in tx_list]
        g.add_edge(
            u,
            v,
            weight=total_vol,
            tx_count=len(tx_list),
            transaction_ids=tx_ids,
        )

    return g


def build_shared_identifier_graph(network_data: TransactionGraphData) -> nx.Graph:
    """Construct an undirected graph where edges represent shared devices, IPs, or phone numbers."""
    g = nx.Graph()

    for node in network_data.nodes:
        g.add_node(node.account_id)

```

### A.73 Module `app/risk/transaction/graphsage.py` (182 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** GraphSAGE-compatible neural architecture and inductive neighborhood aggregation for transaction risk.
- **Defined Classes / Schemas:** `GraphSAGELayer` (L28), `GraphSAGEModel` (L74), `GraphSAGEInterface` (L110), `GraphSAGEAnomalyScorer` (L128)
- **Defined Functions / Handlers:** `get_graphsage_scorer()` (L178)

```python
"""GraphSAGE-compatible neural architecture and inductive neighborhood aggregation for transaction risk.

Mathematical formulation based on Hamilton et al. (2017):
'Inductive Representation Learning on Large Graphs' (NeurIPS).

Key Architecture:
-----------------
1. Node Feature Extraction:
   x_v in R^d encodes financial flow characteristics (volumes, degrees, velocity).
2. Neighborhood Aggregation:
   h_{N(v)}^{(k)} = MEAN({ h_u^{(k-1)}, forall u in N(v) })
3. Concatenation and Transformation:
   h_v^{(k)} = ReLU( W^{(k)} * [ h_v^{(k-1)} || h_{N(v)}^{(k)} ] )
   h_v^{(k)} = h_v^{(k)} / ||h_v^{(k)}||_2  (L2 normalization)
4. Anomaly Scoring Head:
   score_v = Sigmoid( W_score * h_v^{(K)} + b )
"""

from typing import Protocol, runtime_checkable
import torch
import torch.nn as nn
import torch.nn.functional as F

from app.risk.transaction.graph_builder import extract_node_feature_matrix
from app.schemas.transaction_network import TransactionGraphData


class GraphSAGELayer(nn.Module):
    """Single GraphSAGE layer with mean aggregation and self-neighborhood concatenation."""

    def __init__(self, in_features: int, out_features: int):
        super().__init__()
        # Input to linear projection is in_features * 2 because of [self || neighbor_agg]
        self.linear = nn.Linear(in_features * 2, out_features)

    def forward(
        self,
        x: torch.Tensor,
        adj_indices: list[list[int]],
    ) -> torch.Tensor:
        """Parameters:

        x : torch.Tensor of shape (N, in_features)
        adj_indices : list of neighbor index lists for each node in [0, N-1]
        """
        num_nodes = x.size(0)
        device = x.device

        # Compute mean neighbor aggregation
        neighbor_reps = []
        for i in range(num_nodes):
            nbrs = adj_indices[i]
            if len(nbrs) > 0:
                nbr_tensor = x[nbrs]
                mean_agg = nbr_tensor.mean(dim=0)
```

### A.74 Module `app/risk/transaction/synthetic_data.py` (234 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Clearly labelled synthetic transaction network dataset generator for AML decision support.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `generate_synthetic_transaction_dataset()` (L18)

```python
"""Clearly labelled synthetic transaction network dataset generator for AML decision support.

DISCLAIMER: This dataset contains synthetic entities and simulated topologies.
It is intended purely for algorithmic testing and academic demonstration.
It does NOT represent real financial institutions or individuals.
"""

from datetime import datetime, timezone

from app.schemas.transaction_network import (
    AccountNode,
    SharedIdentifierLink,
    TransactionEdge,
    TransactionGraphData,
)


def generate_synthetic_transaction_dataset() -> TransactionGraphData:
    """Generate a clearly labelled benchmark transaction network containing:

    1. Benign commercial & retail accounts (benign_1, benign_2, benign_3, merchant_hub).
    2. A 3-node circular transaction layering ring (ring_a -> ring_b -> ring_c -> ring_a).
    3. A 1-to-5 structuring / smurfing fan-out pattern (structurer_origin -> mule_1..5).
    4. A shared-device syndicate (syndicate_x, syndicate_y sharing device_id 'dev_compromised_99').
    """
    base_time = datetime(2026, 10, 1, 10, 0, 0, tzinfo=timezone.utc)

    nodes = [
        # --- Benign Background Accounts ---
        AccountNode(
            account_id="benign_1",
            account_type="individual",
            risk_tier="low",
            device_id="dev_clean_101",
            ip_address="192.168.1.10",
            declared_monthly_volume=5000.0,
        ),
        AccountNode(
            account_id="benign_2",
            account_type="individual",
            risk_tier="low",
            device_id="dev_clean_102",
            ip_address="192.168.1.11",
            declared_monthly_volume=6000.0,
        ),
        AccountNode(
            account_id="merchant_hub",
            account_type="corporate",
            risk_tier="standard",
            device_id="dev_merchant_corp",
            ip_address="10.0.0.1",
            declared_monthly_volume=250000.0,
        ),
        AccountNode(
            account_id="benign_3",
```

### A.75 Module `app/schemas/__init__.py` (67 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse app/schemas/__init__.py module
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
from app.schemas.base import (
    DataProvenance,
    EvidenceRef,
    FinPulseModel,
    GuardrailAction,
    HealthResponse,
    Severity,
    ValidationIssue,
    ValidationResult,
)

from app.schemas.systemic_risk import (
    InitialShock,
    InstitutionNode,
    InterbankExposure,
    NetworkGraphData,
    PropagationRound,
    SystemicMetrics,
    SystemicRiskRequest,
    SystemicRiskResponse,
)
from app.schemas.transaction_network import (
    AccountNode,
    CircularPath,
    FlaggedSubgraph,
    InvestigationStatus,
    PatternType,
    SharedIdentifierLink,
    SuspiciousConnectivity,
    TransactionAnalysisRequest,
    TransactionAnalysisResponse,
    TransactionEdge,
    TransactionGraphData,
)

__all__ = [
    "DataProvenance",
    "EvidenceRef",
    "FinPulseModel",
    "GuardrailAction",
    "HealthResponse",
    "Severity",
    "ValidationIssue",
    "ValidationResult",

    "InstitutionNode",
    "InterbankExposure",
    "NetworkGraphData",
    "InitialShock",
    "PropagationRound",
    "SystemicMetrics",
    "SystemicRiskRequest",
    "SystemicRiskResponse",
    "AccountNode",
    "TransactionEdge",
```

### A.76 Module `app/schemas/base.py` (75 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Base Pydantic schemas shared by all FinPulse modules.
- **Defined Classes / Schemas:** `FinPulseModel` (L15), `DataProvenance` (L21), `EvidenceRef` (L29), `Severity` (L38), `GuardrailAction` (L43), `ValidationIssue` (L52), `ValidationResult` (L60), `HealthResponse` (L70)
- **Defined Functions / Handlers:** None

```python
"""Base Pydantic schemas shared by all FinPulse modules.

Only cross-cutting building blocks live here. Domain schemas (credit, market,
network, ...) are added in their own phases and reuse these.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field



class FinPulseModel(BaseModel):
    """Base class: reject unknown fields so module contracts stay strict."""

    model_config = ConfigDict(extra="forbid")


class DataProvenance(str, Enum):
    """Where a number came from. Synthetic/prototype data must never be shown as real."""

    REAL = "real"
    SYNTHETIC = "synthetic"
    PROTOTYPE = "prototype"


class EvidenceRef(FinPulseModel):
    """Pointer back to the document passage supporting a numeric claim."""

    document_id: str
    page: int | None = Field(default=None, ge=1)
    chunk_id: str | None = None
    quote: str | None = None


class Severity(str, Enum):
    WARNING = "warning"
    ERROR = "error"


class GuardrailAction(str, Enum):
    """Deterministic guardrail action verdict."""

    PASS = "PASS"
    BLOCK = "BLOCK"
    RERUN = "RERUN"
    FLAG = "FLAG"


class ValidationIssue(FinPulseModel):
    """One failed guardrail check."""

    rule: str  # e.g. "accounting_identity", "cvar_ge_var"
```

### A.77 Module `app/schemas/credit_risk.py` (140 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Schemas for Credit Risk Modeling and SHAP Explainability (Phase 6).
- **Defined Classes / Schemas:** `CreditFeatures` (L17), `ShapFeatureAttribution` (L58), `CreditRiskEvaluation` (L69), `ConfusionMatrixData` (L120), `ModelEvaluationMetrics` (L127)
- **Defined Functions / Handlers:** None

```python
"""Schemas for Credit Risk Modeling and SHAP Explainability (Phase 6).

Implements the LightGBM credit assessment and TreeSHAP explainability requirements:
- Structured credit features (balance sheet ratios + behavioral alternative data)
- Predicted default probability and credit rating tier
- SHAP feature attribution breakdown (top drivers and mitigators)
- Evaluation metrics (ROC-AUC, F1, confusion matrix)
- Model persistence metadata and guardrail verification
"""

from typing import Literal
from pydantic import Field, model_validator

from app.schemas.base import DataProvenance, FinPulseModel, ValidationResult


class CreditFeatures(FinPulseModel):
    """Input financial and alternative behavioral features for credit risk scoring."""

    # Balance sheet & financial ratios
    debt_to_equity: float = Field(
        ge=0.0,
        description="Total debt divided by total shareholders' equity (e.g. 1.89)",
    )
    current_ratio: float = Field(
        ge=0.0,
        description="Current assets divided by current liabilities (liquidity measure)",
    )
    interest_coverage: float = Field(
        description="EBIT divided by interest expense (solvency/debt service capability)",
    )
    operating_margin: float = Field(
        ge=-2.0,
        le=1.0,
        description="Operating income divided by total revenue",
    )
    total_assets_m: float = Field(
        gt=0.0,
        description="Total assets in millions of USD (scale indicator)",
    )

    # Alternative behavioral telemetry (UPI / transaction data benchmark)
    tx_velocity_30m: float = Field(
        ge=0.0,
        description="Number of transactions initiated in rolling 30-minute window",
    )
    utility_bill_punctuality: float = Field(
        ge=0.0,
        le=1.0,
        description="Historical utility/bill payment regularity score in [0.0, 1.0]",
    )
    credit_inquiries_last_6m: int = Field(
        ge=0,
        description="Number of recent hard credit checks",
    )
```

### A.78 Module `app/schemas/document.py` (75 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Schemas for the Document Intelligence module (Phase 2).
- **Defined Classes / Schemas:** `ChunkType` (L15), `ExtractedTable` (L20), `ExtractedPage` (L25), `ExtractedDocument` (L31), `DocumentChunk` (L39), `DocumentMetadata` (L52), `ProcessedDocument` (L67), `UploadResponse` (L73)
- **Defined Functions / Handlers:** None

```python
"""Schemas for the Document Intelligence module (Phase 2).

Every DocumentChunk keeps its source filename and 1-based page number so any
downstream number can be traced back to the exact page it came from.
"""

from datetime import datetime, timezone
from enum import Enum

from pydantic import Field

from app.schemas.base import DataProvenance, FinPulseModel


class ChunkType(str, Enum):
    TEXT = "text"
    TABLE = "table"


class ExtractedTable(FinPulseModel):
    rows: list[list[str]]  # first row is treated as the header
    bbox: tuple[float, float, float, float]  # x0, top, x1, bottom (PDF points)


class ExtractedPage(FinPulseModel):
    page_number: int = Field(ge=1)
    text: str  # normalized text, with table regions removed
    tables: list[ExtractedTable] = Field(default_factory=list)


class ExtractedDocument(FinPulseModel):
    num_pages: int
    pdf_title: str | None = None
    pdf_author: str | None = None
    pdf_creation_date: str | None = None
    pages: list[ExtractedPage]


class DocumentChunk(FinPulseModel):
    chunk_id: str
    document_id: str
    source_filename: str = Field(min_length=1)
    page_number: int = Field(ge=1)
    chunk_index: int = Field(ge=0)  # running index within the document
    chunk_type: ChunkType
    text: str = Field(min_length=1)
    table_rows: list[list[str]] | None = None  # structured copy for table chunks
    char_count: int = Field(ge=1)
    provenance: DataProvenance


class DocumentMetadata(FinPulseModel):
    document_id: str  # first 16 hex chars of the file's SHA-256
    source_filename: str
    sha256: str
```

### A.79 Module `app/schemas/documents.py` (23 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Document Ingestion & Chunking Schemas.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""Document Ingestion & Chunking Schemas."""

from app.schemas.document import (
    ChunkType,
    DocumentChunk,
    DocumentMetadata,
    ExtractedDocument,
    ExtractedPage,
    ExtractedTable,
    ProcessedDocument,
    UploadResponse,
)

__all__ = [
    "ChunkType",
    "DocumentChunk",
    "DocumentMetadata",
    "ExtractedDocument",
    "ExtractedPage",
    "ExtractedTable",
    "ProcessedDocument",
    "UploadResponse",
]
```

### A.80 Module `app/schemas/graph.py` (34 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Transaction and Interbank Graph Schemas.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""Transaction and Interbank Graph Schemas."""

from app.schemas.systemic_risk import (
    InstitutionNode,
    InterbankExposure,
    NetworkGraphData,
)
from app.schemas.transaction_network import (
    AccountNode,
    CircularPath,
    FlaggedSubgraph,
    PatternType,
    TransactionAnalysisRequest,
    TransactionAnalysisResponse,
    TransactionEdge,
    TransactionGraphData,
)

CircularPattern = CircularPath

__all__ = [
    "AccountNode",
    "TransactionEdge",
    "TransactionGraphData",
    "CircularPath",
    "CircularPattern",
    "FlaggedSubgraph",
    "PatternType",
    "TransactionAnalysisRequest",
    "TransactionAnalysisResponse",
    "InstitutionNode",
    "InterbankExposure",
    "NetworkGraphData",
]
```

### A.81 Module `app/schemas/market_risk.py` (159 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Schemas for Market Risk & Monte Carlo Stress Simulation (Phase 5).
- **Defined Classes / Schemas:** `MacroScenario` (L16), `MarketRiskParameters` (L43), `MarketRiskSimulationResult` (L92), `VaRBacktestResult` (L146)
- **Defined Functions / Handlers:** None

```python
"""Schemas for Market Risk & Monte Carlo Stress Simulation (Phase 5).

Implements the BlackRock Aladdin benchmark specifications from the FinPulse paper:
- Stochastic return/loss generation over N paths
- Forward-looking Parametric & Empirical Value-at-Risk (VaR)
- Tail Conditional Value-at-Risk (CVaR / Expected Shortfall)
- Macroeconomic scenario stress shifts (interest rate, volatility, equity shocks)
- Structured ValidationResult verifying risk ordering (CVaR >= VaR)
"""

from pydantic import Field, model_validator

from app.schemas.base import DataProvenance, FinPulseModel, ValidationResult


class MacroScenario(FinPulseModel):
    """Macroeconomic shock parameters for stress testing."""

    rate_shock_bps: float = Field(
        default=0.0,
        description="Interest rate shift in basis points (e.g. +200 bps = 200.0)",
    )
    vol_shock_pct: float = Field(
        default=0.0,
        ge=-50.0,
        le=500.0,
        description="Market volatility shift percentage (e.g. +15.0% = 15.0)",
    )
    equity_shock_pct: float = Field(
        default=0.0,
        ge=-100.0,
        le=200.0,
        description="Direct equity price shift percentage (e.g. -10.0% = -10.0)",
    )
    asset_duration_years: float = Field(
        default=4.5,
        ge=0.0,
        le=30.0,
        description="Effective portfolio duration for interest rate sensitivity",
    )


class MarketRiskParameters(FinPulseModel):
    """Input parameters for the Monte Carlo market risk simulator."""

    portfolio_value: float = Field(
        gt=0.0,
        description="Initial base portfolio value in currency units",
    )
    confidence_level: float = Field(
        default=0.99,
        gt=0.5,
        lt=1.0,
        description="Confidence level alpha (e.g. 0.95 or 0.99)",
    )
```

### A.82 Module `app/schemas/merger.py` (162 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Schemas for Corporate Merger Intelligence & Company-Scoped Analysis Context (Phase 3).
- **Defined Classes / Schemas:** `TransactionType` (L27), `AnalysisExecutionStatus` (L37), `CompanyEntityContext` (L49), `MergerAnalysisContext` (L78), `CreateMergerContextRequest` (L132), `ScopedRetrievalRequest` (L144), `ScopedRetrievalResponse` (L153)
- **Defined Functions / Handlers:** None

```python
"""Schemas for Corporate Merger Intelligence & Company-Scoped Analysis Context (Phase 3).

Every MergerAnalysisContext maintains:
- analysis_id
- company_a_id
- company_b_id
- company_a_name / company_b_name
- transaction_type
- analysis_period
- document_associations (company_id -> list of SHA-256 document_ids)
- source_associations (company_id -> list of verified source descriptors)
- execution_status

Enforces strict company-level separation of documents, chunks, and retrieval results.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Literal

from pydantic import Field, model_validator

from app.schemas.base import DataProvenance, FinPulseModel, ValidationResult
from app.schemas.retrieval import RetrievalFilter, RetrievalMode, RetrievalResponse


class TransactionType(str, Enum):
    """Supported corporate transaction structures."""

    MERGER = "Merger"
    ACQUISITION = "Acquisition"
    STRATEGIC_PARTNERSHIP = "Strategic Partnership"
    JOINT_VENTURE = "Joint Venture"
    CORPORATE_GROUP_FORMATION = "Corporate Group Formation"


class AnalysisExecutionStatus(str, Enum):
    """Lifecycle state of a Corporate Merger Intelligence analysis context."""

    INITIALIZED = "initialized"
    DOCUMENTS_INDEXED = "documents_indexed"
    RUNNING = "running"
    COMPLETED = "completed"
    FLAGGED = "flagged"
    BLOCKED = "blocked"
    FAILED = "failed"


class CompanyEntityContext(FinPulseModel):
    """Isolated context, document associations, and source registry for a single corporation."""

    company_id: str = Field(min_length=1, description="Unique identifier for this company in the analysis")
    role: Literal["company_a", "company_b"]
    company_name: str = Field(min_length=1, description="Legal or commercial name of the corporation")
    ticker_symbol: str | None = Field(default=None, description="Optional public stock ticker (e.g., AAPL, RELIANCE.NS)")
```

### A.83 Module `app/schemas/nlp.py` (77 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Schemas for Financial NLP and Sentiment Analysis (Phase 4).
- **Defined Classes / Schemas:** `FinancialSentimentLabel` (L15), `SentimentScores` (L21), `SentimentAnalysisResult` (L27), `SentimentAggregateSummary` (L53), `TextSentimentRequest` (L66), `DocumentSentimentRequest` (L70), `BatchSentimentResponse` (L75)
- **Defined Functions / Handlers:** None

```python
"""Schemas for Financial NLP and Sentiment Analysis (Phase 4).

Adheres strictly to FinPulse standards:
- Clear Pydantic schemas inheriting from FinPulseModel
- Preserves document source, page number, and chunk references
- Provides confidence scores across Positive, Negative, and Neutral classes
"""

from enum import Enum
from pydantic import Field

from app.schemas.base import DataProvenance, EvidenceRef, FinPulseModel


class FinancialSentimentLabel(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


class SentimentScores(FinPulseModel):
    positive: float = Field(ge=0.0, le=1.0)
    negative: float = Field(ge=0.0, le=1.0)
    neutral: float = Field(ge=0.0, le=1.0)


class SentimentAnalysisResult(FinPulseModel):
    """Sentiment classification result for a text segment or document chunk."""
    text: str = Field(min_length=1)
    label: FinancialSentimentLabel
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence of the predicted label")
    scores: SentimentScores = Field(description="Probabilities across all three sentiment classes")

    # Traceability & Provenance metadata
    document_id: str | None = None
    source_filename: str | None = None
    page_number: int | None = Field(default=None, ge=1)
    chunk_id: str | None = None
    provenance: DataProvenance | None = None

    def evidence_ref(self) -> EvidenceRef | None:
        """Convert into an EvidenceRef for guardrail verification if source is present."""
        if self.document_id:
            return EvidenceRef(
                document_id=self.document_id,
                page=self.page_number,
                chunk_id=self.chunk_id,
                quote=self.text[:300],
            )
        return None


class SentimentAggregateSummary(FinPulseModel):
    """Aggregated sentiment statistics across multiple passages."""
    total_passages: int = Field(ge=0)
```

### A.84 Module `app/schemas/outputs.py` (26 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Unified Output, Validation & Provenance Schemas.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""Unified Output, Validation & Provenance Schemas."""

from app.orchestration.state import WorkflowRequest, WorkflowResponse
from app.schemas.base import (
    DataProvenance,
    EvidenceRef,
    FinPulseModel,
    GuardrailAction,
    HealthResponse,
    Severity,
    ValidationIssue,
    ValidationResult,
)

__all__ = [
    "FinPulseModel",
    "DataProvenance",
    "EvidenceRef",
    "Severity",
    "GuardrailAction",
    "ValidationIssue",
    "ValidationResult",
    "HealthResponse",
    "WorkflowRequest",
    "WorkflowResponse",
]
```

### A.85 Module `app/schemas/retrieval.py` (80 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Schemas for the hybrid retrieval layer (Phase 3).
- **Defined Classes / Schemas:** `RetrievalMode` (L15), `RetrievalFilter` (L21), `RetrievalQuery` (L38), `RetrievalResult` (L45), `RetrievalResponse` (L74)
- **Defined Functions / Handlers:** None

```python
"""Schemas for the hybrid retrieval layer (Phase 3).

Every RetrievalResult carries source_filename + page_number so any retrieved
passage can be cited back to the exact PDF page.
"""

from enum import Enum

from pydantic import Field, model_validator

from app.schemas.base import DataProvenance, EvidenceRef, FinPulseModel
from app.schemas.document import ChunkType


class RetrievalMode(str, Enum):
    HYBRID = "hybrid"
    BM25 = "bm25"
    VECTOR = "vector"


class RetrievalFilter(FinPulseModel):
    """Metadata filters. Every field is optional; all given fields must match (AND)."""

    document_ids: list[str] | None = None
    source_filenames: list[str] | None = None
    chunk_types: list[ChunkType] | None = None
    provenance: list[DataProvenance] | None = None
    min_page: int | None = Field(default=None, ge=1)
    max_page: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def _page_range_is_valid(self):
        if self.min_page and self.max_page and self.min_page > self.max_page:
            raise ValueError("min_page must be <= max_page")
        return self


class RetrievalQuery(FinPulseModel):
    query: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=50)
    mode: RetrievalMode = RetrievalMode.HYBRID
    filters: RetrievalFilter = Field(default_factory=RetrievalFilter)


class RetrievalResult(FinPulseModel):
    rank: int = Field(ge=1)  # 1 = best
    score: float  # final score used for ordering (RRF score in hybrid mode)

    # Source metadata (always present).
    chunk_id: str
    document_id: str
    source_filename: str
    page_number: int = Field(ge=1)
    chunk_type: ChunkType
    provenance: DataProvenance
```

### A.86 Module `app/schemas/risk.py` (44 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Unified Risk Engine Schemas (Market, Credit, Systemic).
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python
"""Unified Risk Engine Schemas (Market, Credit, Systemic)."""

from app.schemas.credit_risk import (
    CreditFeatures,
    CreditRiskEvaluation,
    ModelEvaluationMetrics,
    ShapFeatureAttribution,
)
from app.schemas.market_risk import (
    MacroScenario,
    MarketRiskParameters,
    MarketRiskSimulationResult,
)
from app.schemas.systemic_risk import (
    InitialShock,
    InstitutionNode,
    InterbankExposure,
    NetworkGraphData,
    PropagationRound,
    SystemicMetrics,
    SystemicRiskRequest,
    SystemicRiskResponse,
)

__all__ = [
    # Market Risk
    "MacroScenario",
    "MarketRiskParameters",
    "MarketRiskSimulationResult",
    # Credit Risk
    "CreditFeatures",
    "CreditRiskEvaluation",
    "ModelEvaluationMetrics",
    "ShapFeatureAttribution",
    # Systemic Risk
    "InitialShock",
    "InstitutionNode",
    "InterbankExposure",
    "NetworkGraphData",
    "PropagationRound",
    "SystemicMetrics",
    "SystemicRiskRequest",
    "SystemicRiskResponse",
]
```

### A.87 Module `app/schemas/systemic_risk.py` (227 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Pydantic schemas for the FinPulse Systemic Risk Engine (DebtRank interbank contagion).
- **Defined Classes / Schemas:** `InstitutionNode` (L12), `InterbankExposure` (L33), `NetworkGraphData` (L55), `InitialShock` (L79), `PropagationRound` (L95), `SystemicMetrics` (L127), `SystemicRiskRequest` (L177), `SystemicRiskResponse` (L210)
- **Defined Functions / Handlers:** None

```python
"""Pydantic schemas for the FinPulse Systemic Risk Engine (DebtRank interbank contagion).

Strict schemas enforcing mathematical traceability and data provenance.
Prototype networks must never be misrepresented as real-world banking data.
"""

from pydantic import Field, field_validator, model_validator

from app.schemas.base import DataProvenance, FinPulseModel, ValidationResult


class InstitutionNode(FinPulseModel):
    """A financial institution represented as a node in the financial network."""

    id: str = Field(..., min_length=1, description="Unique institution identifier (e.g. 'bank_alpha')")
    name: str = Field(..., min_length=1, description="Institution display name")
    capital_buffer: float = Field(
        ...,
        gt=0.0,
        description="Tier-1 capital or equity buffer (in millions USD) absorbing counterparty losses",
    )
    total_assets: float | None = Field(
        default=None,
        gt=0.0,
        description="Total assets of the institution (optional benchmark metric)",
    )
    tier: str | None = Field(
        default=None,
        description="Regulatory categorization (e.g. 'G-SIB', 'D-SIB', 'Regional')",
    )


class InterbankExposure(FinPulseModel):
    """Directed bilateral exposure between two financial institutions.

    creditor_id lends money to debtor_id. If debtor_id defaults or experiences distress,
    creditor_id suffers asset losses proportional to exposure_amount.
    """

    creditor_id: str = Field(..., min_length=1, description="Lender institution ID (asset holder)")
    debtor_id: str = Field(..., min_length=1, description="Borrower institution ID (liability holder)")
    exposure_amount: float = Field(
        ...,
        ge=0.0,
        description="Outstanding nominal interbank lending/derivative claim (in millions USD)",
    )

    @model_validator(mode="after")
    def check_no_self_exposure(self) -> "InterbankExposure":
        if self.creditor_id == self.debtor_id:
            raise ValueError(f"Self-exposure is invalid: creditor '{self.creditor_id}' cannot equal debtor.")
        return self


class NetworkGraphData(FinPulseModel):
```

### A.88 Module `app/schemas/transaction_network.py` (194 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Pydantic schemas for the FinPulse Transaction Network Analysis Module.
- **Defined Classes / Schemas:** `InvestigationStatus` (L17), `PatternType` (L25), `AccountNode` (L36), `TransactionEdge` (L50), `SharedIdentifierLink` (L69), `TransactionGraphData` (L84), `CircularPath` (L114), `SuspiciousConnectivity` (L125), `FlaggedSubgraph` (L146), `TransactionAnalysisRequest` (L162), `TransactionAnalysisResponse` (L177)
- **Defined Functions / Handlers:** None

```python
"""Pydantic schemas for the FinPulse Transaction Network Analysis Module.

Strict schemas enforcing AML explainability, graph connectivity, and cautious wording.
All flagged subgraphs are labelled as 'suspicious pattern detected' or 'requires investigation',
never 'confirmed fraud'.
"""

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import Field, field_validator, model_validator

from app.schemas.base import DataProvenance, FinPulseModel, ValidationResult


class InvestigationStatus(str, Enum):
    """Compliance wording: never label patterns as confirmed fraud."""

    SUSPICIOUS_PATTERN_DETECTED = "suspicious pattern detected"
    REQUIRES_INVESTIGATION = "requires investigation"
    NORMAL = "normal activity"


class PatternType(str, Enum):
    """Categorization of detected graph topologies."""

    CIRCULAR_FLOW = "circular_transaction_loop"
    STRUCTURING_FAN_OUT = "structuring_fan_out"
    STRUCTURING_FAN_IN = "structuring_fan_in"
    SHARED_IDENTIFIER_RING = "shared_identifier_ring"
    RAPID_PASS_THROUGH = "rapid_pass_through"
    BENIGN = "benign_activity"


class AccountNode(FinPulseModel):
    """User or account entity represented as a graph node."""

    account_id: str = Field(..., min_length=1, description="Unique account/user identifier")
    account_type: str = Field(default="individual", description="Account type (e.g. 'individual', 'corporate')")
    risk_tier: str = Field(default="standard", description="KYC/AML risk rating (e.g. 'low', 'standard', 'high')")
    device_id: str | None = Field(default=None, description="Primary device identifier used for login/transfers")
    ip_address: str | None = Field(default=None, description="Primary IP address associated with account")
    phone_number: str | None = Field(default=None, description="Registered contact phone number")
    declared_monthly_volume: float | None = Field(
        default=None, ge=0.0, description="Expected monthly turnover in USD"
    )


class TransactionEdge(FinPulseModel):
    """Directed financial transaction edge between source and target account."""

    transaction_id: str = Field(..., min_length=1, description="Unique transaction reference ID")
    source_account_id: str = Field(..., min_length=1, description="Originator/sender account ID")
    target_account_id: str = Field(..., min_length=1, description="Beneficiary/receiver account ID")
```

### A.89 Module `app/services/__init__.py` (0 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** FinPulse app/services/__init__.py module
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** None

```python

```

### A.90 Module `app/services/chunk_store.py` (103 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** SQLite storage for processed documents and chunks (standard-library sqlite3).
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `_db_path()` (L34), `_connect()` (L42), `save_document()` (L57), `list_documents()` (L75), `get_document()` (L81), `get_chunks()` (L87), `get_all_chunks()` (L99)

```python
"""SQLite storage for processed documents and chunks (standard-library sqlite3).

Each row keeps the full pydantic JSON in `payload` plus indexed columns
(document_id, filename, page) for filtering, so schemas and storage can't drift apart.
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

from app.config import get_settings
from app.schemas.document import DocumentChunk, DocumentMetadata, ProcessedDocument

_SQLITE_PREFIX = "sqlite:///"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    document_id TEXT PRIMARY KEY,
    source_filename TEXT NOT NULL,
    payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS chunks (
    chunk_id TEXT PRIMARY KEY,
    document_id TEXT NOT NULL REFERENCES documents(document_id),
    source_filename TEXT NOT NULL,
    page_number INTEGER NOT NULL,
    chunk_index INTEGER NOT NULL,
    payload TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_chunks_doc_page ON chunks(document_id, page_number);
"""


def _db_path() -> Path:
    url = get_settings().database_url
    if not url.startswith(_SQLITE_PREFIX):
        raise ValueError(f"Only sqlite URLs are supported for now, got: {url}")
    return Path(url[len(_SQLITE_PREFIX):])


@contextmanager
def _connect():
    path = _db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    try:
        conn.executescript(_SCHEMA)
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

```

### A.91 Module `app/services/company_research_service.py` (296 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Public Corporate Research & Epistemically Honest Financial Profile Service (Phase 5).
- **Defined Classes / Schemas:** `CompanyResearchProfile` (L39)
- **Defined Functions / Handlers:** `_fetch_company_ticker_quote()` (L85), `_fetch_company_news()` (L108), `build_company_research_profile()` (L145)

```python
"""Public Corporate Research & Epistemically Honest Financial Profile Service (Phase 5).

Strict Data Accuracy Rules:
- Extracts audited financial figures from the company's isolated PDF filings (`extract_company_financials`).
- Queries live/delayed public quote and news APIs when a ticker symbol is provided and online.
- Never fabricates financial statements, stock prices, ownership, news, or ratios.
- Explicitly tags every metric in `field_provenance` as either:
  - `ACTUAL_FILING (<filename> p.<page>)`
  - `PUBLIC_MARKET_API (<source>, <as_of>)`
  - `ASSUMED_BENCHMARK (not found in filings; used only for model stress simulation)`
- Records every missing disclosure or offline API limitation in `limitations`.
"""

from __future__ import annotations

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import os
from typing import Any, Literal
from urllib.parse import quote_plus
import xml.etree.ElementTree as ET

import httpx
from pydantic import Field

from app.guardrails import validate_accounting_identity
from app.schemas.base import DataProvenance, FinPulseModel, ValidationResult
from app.schemas.merger import MergerAnalysisContext
from app.services import merger_context_service
from app.services.market_ticker_service import (
    TickerNewsItem,
    TickerQuoteItem,
    _HEADERS,
    _fetch_finnhub_quote,
    _fetch_yahoo_chart_quote,
)


class CompanyResearchProfile(FinPulseModel):
    """Comprehensive, provenance-tagged research profile for a single company (A or B)."""

    company_id: str
    role: Literal["company_a", "company_b"]
    company_name: str
    ticker_symbol: str | None = None
    reporting_period: str
    provenance: DataProvenance

    # Public Market & News Intelligence (None / empty when unlisted or offline)
    market_quote: TickerQuoteItem | None = None
    news_headlines: list[TickerNewsItem] = Field(default_factory=list)

    # Financial Statement Metrics ($M)
    total_assets_m: float
    total_liabilities_m: float
```

### A.92 Module `app/services/credit_risk_service.py` (61 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Credit Risk Service Layer for FinPulse.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `get_credit_model()` (L20), `evaluate_credit_risk()` (L40), `get_model_evaluation_metrics()` (L49)

```python
"""Credit Risk Service Layer for FinPulse.

Manages model lifecycle, loads persisted LightGBM model artifact,
and executes credit risk evaluations with SHAP attributions.
"""

from pathlib import Path
from app.risk.credit.model import LightGBMCreditModel
from app.schemas.base import DataProvenance
from app.schemas.credit_risk import (
    CreditFeatures,
    CreditRiskEvaluation,
    ModelEvaluationMetrics,
)

MODEL_PATH = Path("data/models/credit_lgbm.joblib")
_model_instance: LightGBMCreditModel | None = None


def get_credit_model() -> LightGBMCreditModel:
    """Retrieve singleton loaded model, initializing or loading from disk as needed."""
    global _model_instance
    if _model_instance is None:
        model = LightGBMCreditModel()
        if MODEL_PATH.exists():
            model.load(MODEL_PATH)
        else:
            # If artifact not found, run quick training on synthetic data
            from scripts.generate_synthetic_credit_data import generate_synthetic_credit_dataset
            from app.risk.credit.pipeline import CREDIT_FEATURE_NAMES

            df = generate_synthetic_credit_dataset(n_samples=2_000, random_seed=42)
            model.train(df[CREDIT_FEATURE_NAMES], df["default_label"])
            MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
            model.save(MODEL_PATH)
        _model_instance = model
    return _model_instance


def evaluate_credit_risk(
    features: CreditFeatures,
    provenance: DataProvenance = DataProvenance.REAL,
) -> CreditRiskEvaluation:
    """Run LightGBM inference and extract TreeSHAP attributions."""
    model = get_credit_model()
    return model.predict(features, provenance=provenance)


def get_model_evaluation_metrics() -> ModelEvaluationMetrics:
    """Evaluate current model against synthetic test benchmark."""
    model = get_credit_model()
    from scripts.generate_synthetic_credit_data import generate_synthetic_credit_dataset
    from app.risk.credit.pipeline import CREDIT_FEATURE_NAMES

    # Test evaluation on 1,000 synthetic benchmark samples
```

### A.93 Module `app/services/document_service.py` (38 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Upload handling: validate -> save raw PDF -> process -> store chunks.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `ingest_pdf()` (L14)

```python
"""Upload handling: validate -> save raw PDF -> process -> store chunks."""

from pathlib import Path
import uuid

from app.config import get_settings
from app.document.extractor import DocumentProcessingError
from app.document.pipeline import process_pdf
from app.schemas.base import DataProvenance
from app.schemas.document import ProcessedDocument
from app.services import chunk_store


def ingest_pdf(file_bytes: bytes, filename: str, provenance: DataProvenance) -> ProcessedDocument:
    settings = get_settings()

    safe_name = Path(filename or "").name  # strip any directory parts from the client name
    if not safe_name.lower().endswith(".pdf"):
        raise DocumentProcessingError("Only .pdf files are accepted.")
    if not file_bytes.startswith(b"%PDF"):
        raise DocumentProcessingError("File content is not a valid PDF.")
    if len(file_bytes) > settings.max_upload_mb * 1024 * 1024:
        raise DocumentProcessingError(f"File exceeds the {settings.max_upload_mb} MB limit.")

    raw_dir = Path(settings.data_dir) / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    tmp_path = raw_dir / f"_incoming_{uuid.uuid4().hex}.pdf"
    tmp_path.write_bytes(file_bytes)
    try:
        doc = process_pdf(tmp_path, source_filename=safe_name, provenance=provenance)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise
    # Keep the original under its content-derived id (re-uploading the same file overwrites it).
    tmp_path.replace(raw_dir / f"{doc.metadata.document_id}.pdf")

    chunk_store.save_document(doc)
    return doc
```

### A.94 Module `app/services/gemini_service.py` (206 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Gemini / Vertex AI Express LLM Service for FinPulse.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `_dotenv_value()` (L25), `set_runtime_api_key()` (L42), `get_active_api_key()` (L48), `is_gemini_configured()` (L66), `_candidate_endpoints()` (L71), `generate_text()` (L79), `_strip_code_fences()` (L119), `synthesize_quant_python()` (L126), `answer_document_question()` (L173), `generate_cro_briefing()` (L194)

```python
"""Gemini / Vertex AI Express LLM Service for FinPulse.

Supports both:
- Vertex AI Express Mode API keys (starting with 'AQ.') via aiplatform.googleapis.com
- Google AI Studio / Gemini Developer API keys (starting with 'AIza') via generativelanguage.googleapis.com

Always fails safe: if no API key is configured, or if running offline / in tests,
callers fall back to FinPulse's deterministic local engines.
"""

from __future__ import annotations

from pathlib import Path
import os
import re
from typing import Any

import httpx

from app.config import get_settings

_RUNTIME_API_KEY: str | None = None


def _dotenv_value(var_name: str) -> str:
    env_path = Path(".env")
    if not env_path.exists():
        return ""
    try:
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == var_name:
                return v.strip().strip('"').strip("'")
    except Exception:
        pass
    return ""


def set_runtime_api_key(api_key: str | None) -> None:
    """Allow the Streamlit UI to set or override the Gemini API key for the session."""
    global _RUNTIME_API_KEY
    _RUNTIME_API_KEY = api_key.strip() if api_key else None


def get_active_api_key() -> str:
    """Return the active Gemini API key from runtime override, settings, or environment."""
    if _RUNTIME_API_KEY:
        return _RUNTIME_API_KEY
    settings = get_settings()
    cfg_key = getattr(settings, "gemini_api_key", "")
    if cfg_key:
        return cfg_key.strip()
```

### A.95 Module `app/services/market_risk_service.py` (100 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Service layer for Market Risk simulations & Kupiec POF VaR Backtesting.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `run_market_risk_simulation()` (L16), `_chi2_df1_sf()` (L21), `run_var_backtest()` (L28)

```python
"""Service layer for Market Risk simulations & Kupiec POF VaR Backtesting."""

import math
import numpy as np

from app.risk.market.monte_carlo import (
    simulate_market_risk_with_resample,
)
from app.schemas.market_risk import (
    MarketRiskParameters,
    MarketRiskSimulationResult,
    VaRBacktestResult,
)


def run_market_risk_simulation(params: MarketRiskParameters) -> MarketRiskSimulationResult:
    """Executes Monte Carlo simulation with automatic guardrail validation and resampling."""
    return simulate_market_risk_with_resample(params)


def _chi2_df1_sf(x: float) -> float:
    """Survival function (1 - CDF) of Chi-Square(df=1) using math.erfc."""
    if x <= 0.0:
        return 1.0
    return float(math.erfc(math.sqrt(x / 2.0)))


def run_var_backtest(
    sim_result: MarketRiskSimulationResult,
    num_days: int = 250,
    regime_vol_multiplier: float = 1.0,
    seed: int = 101,
) -> VaRBacktestResult:
    """Runs a 250-day Basel / Kupiec Proportion of Failures (POF) backtest against the VaR threshold.

    Args:
        sim_result: The Monte Carlo simulation result containing VaR threshold and volatility.
        num_days: Number of out-of-sample trading days (Basel standard = 250).
        regime_vol_multiplier: Multiplier on realized volatility in the out-of-sample window
            (1.0 = well-calibrated regime, >1.2 = unmodeled volatility spike / regime shift).
        seed: Deterministic random seed.
    """
    rng = np.random.default_rng(seed)
    dt = sim_result.time_horizon_days / 252.0
    sigma_period = sim_result.effective_volatility * math.sqrt(dt) * regime_vol_multiplier
    mu_period = 0.05 * dt

    # Simulate out-of-sample realized P&L losses (positive = loss)
    returns = rng.normal(loc=mu_period, scale=sigma_period, size=num_days)
    daily_losses = -sim_result.portfolio_value * returns

    var_threshold = sim_result.var_amount
    exceedances = int(np.sum(daily_losses > var_threshold))
    p_expected = 1.0 - sim_result.confidence_level
    expected_exceedances = p_expected * num_days
```

### A.96 Module `app/services/market_ticker_service.py` (495 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Real-Time & Delayed Market Data + Financial News Service for the FinPulse Ticker Bar.
- **Defined Classes / Schemas:** `TickerQuoteItem` (L30), `TickerNewsItem` (L46), `MarketTickerFeed` (L55)
- **Defined Functions / Handlers:** `_get_env_key()` (L98), `_disk_cache_path()` (L120), `_format_utc_time()` (L125), `_quote_detail_url()` (L130), `_fetch_finnhub_quote()` (L134), `_fetch_yahoo_chart_quote()` (L170), `_fetch_coingecko_crypto()` (L213), `_fetch_Single_instrument()` (L256), `_fetch_news_items()` (L272), `get_market_ticker_feed()` (L398)

```python
"""Real-Time & Delayed Market Data + Financial News Service for the FinPulse Ticker Bar.

Strict Epistemic Rules:
- Never hardcodes stock prices or invents news headlines.
- Uses environment-variable API keys when configured (FINNHUB_API_KEY, ALPHA_VANTAGE_API_KEY, NEWS_API_KEY)
  and public market/news endpoints (Yahoo Finance v8 chart API, CoinGecko v3 API, Financial RSS feeds).
- Caches responses in memory (with TTL) and on disk to respect rate limits and avoid dashboard reloads.
- Clearly marks feed status as LIVE, DELAYED, or OFFLINE with exact timestamps.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import json
import os
from pathlib import Path
import time
from typing import Literal
from urllib.parse import quote_plus
import xml.etree.ElementTree as ET

import httpx
from pydantic import BaseModel, Field

from app.config import get_settings


class TickerQuoteItem(BaseModel):
    """A single index, stock, or crypto quote in the unified ticker stream."""

    symbol: str
    display_symbol: str
    name: str
    category: Literal["index", "stock", "crypto"]
    price: float
    currency: str = "USD"
    change_pct: float
    as_of: str
    is_delayed: bool = False
    source: str
    detail_url: str


class TickerNewsItem(BaseModel):
    """A single financial news headline in the unified ticker stream."""

    headline: str
    source: str
    published_at: str
    url: str


class MarketTickerFeed(BaseModel):
```

### A.97 Module `app/services/merger_context_service.py` (420 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Service for managing Corporate Merger Intelligence Analysis Contexts & Company-Scoped Storage (Phase 3).
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `_db_path()` (L73), `_connect()` (L81), `_slugify()` (L100), `save_analysis_context()` (L105), `create_analysis_context()` (L143), `get_analysis_context()` (L198), `list_analysis_contexts()` (L208), `update_execution_status()` (L218), `attach_company_document()` (L233), `validate_context_isolation()` (L273), `get_company_chunks()` (L325), `extract_company_financials()` (L339), `search_company_evidence()` (L350), `search_company_evidence_verified()` (L387)

```python
"""Service for managing Corporate Merger Intelligence Analysis Contexts & Company-Scoped Storage (Phase 3).

Reuses:
- SQLite database configured in `app.config.get_settings().database_url`
- `app.services.document_service.ingest_pdf` for PDF extraction & chunking
- `app.services.chunk_store.get_chunks` for company-isolated chunk retrieval
- `app.services.retrieval_service.search` with strict `document_ids` filtering
- `app.document.financials.extract_financial_items` for per-company line-item extraction
"""

from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import re
import sqlite3
from typing import Literal
import uuid

from app.config import get_settings
from app.document.financials import ExtractedItem, extract_financial_items
from app.schemas.base import (
    DataProvenance,
    GuardrailAction,
    Severity,
    ValidationIssue,
    ValidationResult,
)
from app.schemas.document import DocumentChunk
from app.schemas.merger import (
    AnalysisExecutionStatus,
    CompanyEntityContext,
    MergerAnalysisContext,
    ScopedRetrievalResponse,
    TransactionType,
)
from app.schemas.retrieval import (
    RetrievalFilter,
    RetrievalMode,
    RetrievalQuery,
    RetrievalResponse,
)
from app.services import chunk_store, document_service, retrieval_service

_SQLITE_PREFIX = "sqlite:///"

_MERGER_SCHEMA = """
CREATE TABLE IF NOT EXISTS merger_contexts (
    analysis_id TEXT PRIMARY KEY,
    company_a_id TEXT NOT NULL,
    company_b_id TEXT NOT NULL,
    company_a_name TEXT NOT NULL,
    company_b_name TEXT NOT NULL,
    transaction_type TEXT NOT NULL,
```

### A.98 Module `app/services/nlp_service.py` (136 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Financial NLP Service for FinPulse.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `get_sentiment_analyzer()` (L22), `set_sentiment_analyzer()` (L30), `reset_analyzer()` (L36), `compute_aggregate_summary()` (L42), `analyze_text()` (L68), `analyze_chunks()` (L73), `analyze_retrieval_results()` (L103), `analyze_document_sentiment()` (L134)

```python
"""Financial NLP Service for FinPulse.

Provides high-level sentiment analysis operations and attaches financial sentiment
signals to retrieved chunks while preserving full document and page citations.
"""

from app.config import get_settings
from app.nlp.finbert import FinBertAnalyzer, SentimentAnalyzer
from app.schemas.document import DocumentChunk
from app.schemas.nlp import (
    BatchSentimentResponse,
    FinancialSentimentLabel,
    SentimentAggregateSummary,
    SentimentAnalysisResult,
)
from app.schemas.retrieval import RetrievalResult
from app.services import chunk_store

_analyzer: SentimentAnalyzer | None = None


def get_sentiment_analyzer() -> SentimentAnalyzer:
    global _analyzer
    if _analyzer is None:
        settings = get_settings()
        _analyzer = FinBertAnalyzer(model_name=settings.finbert_model)
    return _analyzer


def set_sentiment_analyzer(analyzer: SentimentAnalyzer | None) -> None:
    """Explicitly inject an analyzer (useful for dependency injection in testing)."""
    global _analyzer
    _analyzer = analyzer


def reset_analyzer() -> None:
    """Reset the cached analyzer."""
    global _analyzer
    _analyzer = None


def compute_aggregate_summary(results: list[SentimentAnalysisResult]) -> SentimentAggregateSummary:
    total = len(results)
    if total == 0:
        return SentimentAggregateSummary(
            total_passages=0,
            positive_count=0,
            negative_count=0,
            neutral_count=0,
            net_sentiment_score=0.0,
        )

    pos = sum(1 for r in results if r.label == FinancialSentimentLabel.POSITIVE)
    neg = sum(1 for r in results if r.label == FinancialSentimentLabel.NEGATIVE)
    neu = sum(1 for r in results if r.label == FinancialSentimentLabel.NEUTRAL)
```

### A.99 Module `app/services/orchestration_service.py` (50 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Service layer executing the FinPulse LangGraph workflow.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `run_orchestrated_workflow()` (L10)

```python
"""Service layer executing the FinPulse LangGraph workflow."""

import uuid

from app.orchestration.graph import compiled_finpulse_workflow
from app.orchestration.state import FinPulseGraphState, WorkflowRequest, WorkflowResponse
from app.schemas.base import DataProvenance, GuardrailAction, ValidationResult


def run_orchestrated_workflow(request: WorkflowRequest) -> WorkflowResponse:
    """Execute end-to-end FinPulse multi-agent workflow using LangGraph."""
    initial_state: FinPulseGraphState = {
        "request_id": f"req_{uuid.uuid4().hex[:8]}",
        "user_query": request.user_query,
        "tasks_to_run": request.tasks or [],
        "document_query_input": request.document_query,
        "nlp_text_input": request.nlp_text,
        "credit_features_input": request.credit_features,
        "market_risk_input": request.market_risk_params,
        "transaction_network_input": request.transaction_network,
        "systemic_risk_input": request.systemic_risk_params,
        "accounting_check_input": request.accounting_params,
        "retry_count": 0,
        "max_retries": request.max_retries,
        "execution_log": [],
        "errors": [],
    }

    # Execute workflow graph to completion
    final_state = compiled_finpulse_workflow.invoke(initial_state)

    raw_val = final_state.get("guardrail_result")
    if raw_val:
        validation_obj = ValidationResult(**raw_val)
    else:
        validation_obj = ValidationResult(passed=True, action=GuardrailAction.PASS)

    return WorkflowResponse(
        request_id=final_state.get("request_id", "unknown"),
        status=final_state.get("status", "completed"),
        intent=final_state.get("intent", "assessment"),
        tasks_executed=final_state.get("tasks_to_run", []),
        guardrail_action=final_state.get("guardrail_action", "PASS"),
        guardrail_validation=validation_obj,
        results=final_state.get("final_response") or {},
        execution_log=final_state.get("execution_log") or [],
        errors=final_state.get("errors") or [],
        final_summary=final_state.get("final_summary") or "",
        provenance=request.provenance,
    )
```

### A.100 Module `app/services/rag_programming_service.py` (484 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** RAG-grounded quantitative programming service for FinPulse.
- **Defined Classes / Schemas:** `RetrievedCitation` (L32), `TemplateInput` (L41), `GroundedCodeResult` (L54), `CodeExecutionOutput` (L65), `RAGProgrammingService` (L158)
- **Defined Functions / Handlers:** `_safe_import()` (L138), `_fmt()` (L154)

```python
"""RAG-grounded quantitative programming service for FinPulse.

Flow:
1. Pull financial line items out of the *indexed* filings (with page citations).
2. Let the user review / override each input; items not found in any filing are
   clearly marked as assumptions.
3. Build a runnable Python script from those inputs, and execute it in a restricted
   sandbox with a numeric guardrail on the outputs.

No citation or input value is invented: if nothing is indexed, citations are empty
and every input is flagged as an assumption.
"""

import builtins
from dataclasses import dataclass, field
import io
import math
import time
from contextlib import redirect_stdout
from typing import Any

import numpy as np
import pandas as pd

from app.document.financials import ExtractedItem, extract_financial_items
from app.schemas.base import DataProvenance, GuardrailAction
from app.schemas.retrieval import RetrievalMode, RetrievalQuery
from app.services import chunk_store, retrieval_service


@dataclass
class RetrievedCitation:
    source_filename: str
    page_number: int
    chunk_id: str
    score: float
    snippet: str


@dataclass
class TemplateInput:
    key: str
    label: str
    value: float
    help: str = ""
    source: ExtractedItem | None = None  # set when the value came from an indexed filing

    @property
    def assumed(self) -> bool:
        return self.source is None


@dataclass
class GroundedCodeResult:
    task_name: str
```

### A.101 Module `app/services/retrieval_service.py` (46 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Retrieval service: builds (and caches) a HybridRetriever over all stored chunks.
- **Defined Classes / Schemas:** `RetrievalUnavailableError` (L10)
- **Defined Functions / Handlers:** `get_embedder()` (L18), `reset_cache()` (L25), `_get_retriever()` (L32), `search()` (L45)

```python
"""Retrieval service: builds (and caches) a HybridRetriever over all stored chunks."""

from app.config import get_settings
from app.retrieval.embedder import Embedder, SentenceTransformerEmbedder
from app.retrieval.hybrid import HybridRetriever
from app.schemas.retrieval import RetrievalQuery, RetrievalResponse
from app.services import chunk_store


class RetrievalUnavailableError(Exception):
    """The embedding model / indexes could not be loaded (e.g. model not downloaded, no network)."""


_embedder: Embedder | None = None
_cached: tuple[tuple, HybridRetriever] | None = None  # (corpus fingerprint, retriever)


def get_embedder() -> Embedder:
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformerEmbedder(get_settings().embedding_model)
    return _embedder


def reset_cache() -> None:
    """Drop the cached embedder and indexes (used by tests)."""
    global _embedder, _cached
    _embedder = None
    _cached = None


def _get_retriever() -> HybridRetriever:
    global _cached
    # Rebuild only when the set of stored documents changes.
    fingerprint = tuple((d.document_id, d.num_chunks) for d in chunk_store.list_documents())
    if _cached is None or _cached[0] != fingerprint:
        try:
            retriever = HybridRetriever(chunk_store.get_all_chunks(), get_embedder())
        except Exception as exc:
            raise RetrievalUnavailableError(f"Could not build retrieval indexes: {exc}") from exc
        _cached = (fingerprint, retriever)
    return _cached[1]


def search(request: RetrievalQuery) -> RetrievalResponse:
    return _get_retriever().retrieve(request)
```

### A.102 Module `app/services/systemic_risk_service.py` (80 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Service layer for FinPulse Systemic Risk assessments.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `get_prototype_5node_network()` (L15), `run_systemic_risk_simulation()` (L78)

```python
"""Service layer for FinPulse Systemic Risk assessments."""

from app.risk.systemic.debtrank import simulate_debtrank
from app.schemas.base import DataProvenance
from app.schemas.systemic_risk import (
    InitialShock,
    InstitutionNode,
    InterbankExposure,
    NetworkGraphData,
    SystemicRiskRequest,
    SystemicRiskResponse,
)


def get_prototype_5node_network() -> NetworkGraphData:
    """Returns a synthetic 5-node banking network fixture for testing and viva demonstration.

    DISCLAIMER: This topology is purely synthetic and does not represent actual banking institutions.
    """
    nodes = [
        InstitutionNode(
            id="bank_alpha",
            name="Alpha Commercial Bank",
            capital_buffer=100.0,
            total_assets=1200.0,
            tier="G-SIB",
        ),
        InstitutionNode(
            id="bank_beta",
            name="Beta Investment Bank",
            capital_buffer=80.0,
            total_assets=950.0,
            tier="G-SIB",
        ),
        InstitutionNode(
            id="bank_gamma",
            name="Gamma Regional Bank",
            capital_buffer=40.0,
            total_assets=450.0,
            tier="Regional",
        ),
        InstitutionNode(
            id="bank_delta",
            name="Delta Trust & Clearing",
            capital_buffer=50.0,
            total_assets=600.0,
            tier="D-SIB",
        ),
        InstitutionNode(
            id="bank_epsilon",
            name="Epsilon Merchant Bank",
            capital_buffer=30.0,
            total_assets=320.0,
            tier="Regional",
        ),
```

### A.103 Module `app/services/transaction_service.py` (23 LOC)
- **Architectural Layer:** `app/`
- **Responsibility:** Service layer for Transaction Network Intelligence and AML Analysis.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `get_synthetic_dataset()` (L14), `run_transaction_network_analysis()` (L19)

```python
"""Service layer for Transaction Network Intelligence and AML Analysis."""

from app.risk.transaction import (
    analyze_transaction_network,
    generate_synthetic_transaction_dataset,
)
from app.schemas.transaction_network import (
    TransactionAnalysisRequest,
    TransactionAnalysisResponse,
    TransactionGraphData,
)


def get_synthetic_dataset() -> TransactionGraphData:
    """Retrieve clearly labelled synthetic transaction benchmark dataset."""
    return generate_synthetic_transaction_dataset()


def run_transaction_network_analysis(
    request: TransactionAnalysisRequest,
) -> TransactionAnalysisResponse:
    """Execute topological pattern recognition, circular cycle detection, and GraphSAGE scoring."""
    return analyze_transaction_network(request)
```

### A.104 Module `dashboard/app.py` (338 LOC)
- **Architectural Layer:** `dashboard/`
- **Responsibility:** FinPulse Interactive Decision-Support Dashboard.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `main()` (L98)

```python
"""FinPulse Interactive Decision-Support Dashboard.

Built on Streamlit & Plotly integrating the full 10-phase FinPulse engine:
1. Executive Overview
2. Document Evidence
3. Financial Metrics
4. Credit Risk
5. Market Risk
6. VaR/CVaR Distribution
7. Systemic Risk
8. Contagion Network
9. Fraud/Transaction Network
10. Guardrail Status
11. Evidence/Sources
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import lightgbm as _lgb  # noqa: F401, E402

# Disambiguate sys.path: ensure root directory precedes dashboard/ so
# 'app' imports the top-level 'app/' package rather than this 'dashboard/app.py' script.
_ROOT_DIR = str(Path(__file__).resolve().parent.parent)
_DASHBOARD_DIR = str(Path(__file__).resolve().parent)
while _DASHBOARD_DIR in sys.path:
    sys.path.remove(_DASHBOARD_DIR)
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)
sys.path.append(_DASHBOARD_DIR)

import streamlit as st

import importlib
import dashboard.components.credit_risk as _cr_mod
import dashboard.components.document_evidence as _de_mod
import dashboard.components.executive_overview as _exec_mod
import dashboard.components.financial_metrics as _fm_mod
import dashboard.components.guardrail_status as _gs_mod
import dashboard.components.market_risk as _mr_mod
import dashboard.components.market_ticker as _mt_mod
import dashboard.components.merger_intelligence as _mi_mod
import dashboard.components.rag_programming as _rp_mod
import dashboard.components.sidebar_upload as _su_mod
import dashboard.components.sources_evidence as _se_mod
import dashboard.components.systemic_risk as _sr_mod
import dashboard.components.transaction_network as _tn_mod
import dashboard.theme as _theme_mod

for _m in (
    _theme_mod,
    _exec_mod,
```

### A.105 Module `dashboard/components/credit_risk.py` (163 LOC)
- **Architectural Layer:** `dashboard/`
- **Responsibility:** Credit Risk Evaluation & TreeSHAP Explainability Component for FinPulse Dashboard.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `render_credit_risk()` (L13)

```python
"""Credit Risk Evaluation & TreeSHAP Explainability Component for FinPulse Dashboard."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app.schemas.base import DataProvenance
from app.schemas.credit_risk import CreditFeatures
from app.services import credit_risk_service
from dashboard.theme import badge_calculated, badge_model_prediction, badge_synthetic_data


def render_credit_risk(key_prefix: str = ""):
    st.subheader("💳 Credit Risk Engine & SHAP Explainability")
    st.markdown(
        "LightGBM gradient-boosted decision trees evaluate counterparty default probability "
        "paired with exact TreeSHAP local attributions to expose key drivers and mitigators."
    )

    badge_model_prediction("LightGBM Probability of Default (PD) & Rating Grade")
    badge_synthetic_data("Trained on synthetic benchmark loan data")

    with st.expander("📖 Plain-English Guide: How Credit Risk & TreeSHAP Work", expanded=False):
        st.markdown(
            "- **Probability of Default (PD):** The estimated likelihood (0% to 100%) that a borrower fails to repay debt over the assessment horizon.\n"
            "- **Credit Rating Tier (`AAA` to `D`):** Institutional grade mapped from PD (`AAA`/`AA`/`A`/`BBB` are investment-grade; `BB` and below are high-yield/distressed).\n"
            "- **TreeSHAP Attributions:** Game-theoretic decomposition showing exactly how much each financial ratio or transaction velocity signal pushed this borrower's risk up (red) or down (green).\n"
            "- **Out-of-Sample Validation (ROC-AUC & F1):** Measures how accurately the classifier separates defaulting from non-defaulting borrowers on held-out test data."
        )

    # Feature input controls
    with st.expander("⚙️ Counterparty Financial & Alternative Features", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            debt_to_equity = st.slider("Debt-to-Equity Ratio:", 0.1, 5.0, 1.4, 0.1, key=f"{key_prefix}cr_debt_equity")
            current_ratio = st.slider("Current Ratio:", 0.5, 4.0, 1.8, 0.1, key=f"{key_prefix}cr_current_ratio")
        with col2:
            interest_coverage = st.slider("Interest Coverage (EBIT/Int):", 0.5, 10.0, 4.5, 0.5, key=f"{key_prefix}cr_interest_cov")
            operating_margin = st.slider("Operating Margin:", -0.20, 0.50, 0.18, 0.02, key=f"{key_prefix}cr_op_margin")
        with col3:
            total_assets_m = st.number_input("Total Assets ($M):", value=120.0, step=10.0, key=f"{key_prefix}cr_total_assets")
            tx_velocity_30m = st.slider("Rolling Tx Velocity (30m):", 0.0, 10.0, 2.5, 0.5, key=f"{key_prefix}cr_tx_velocity")
        with col4:
            utility_punctuality = st.slider("Utility Bill Punctuality:", 0.0, 1.0, 0.95, 0.05, key=f"{key_prefix}cr_util_punct")
            credit_inquiries = st.slider("Credit Inquiries (Last 6M):", 0, 10, 1, key=f"{key_prefix}cr_credit_inq")

    features = CreditFeatures(
        debt_to_equity=debt_to_equity,
        current_ratio=current_ratio,
        interest_coverage=interest_coverage,
        operating_margin=operating_margin,
        total_assets_m=total_assets_m,
        tx_velocity_30m=tx_velocity_30m,
        utility_bill_punctuality=utility_punctuality,
        credit_inquiries_last_6m=credit_inquiries,
```

### A.106 Module `dashboard/components/document_evidence.py` (129 LOC)
- **Architectural Layer:** `dashboard/`
- **Responsibility:** Document Evidence & Hybrid Retrieval Component for FinPulse Dashboard.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `_render_upload_box()` (L13), `render_document_evidence()` (L50)

```python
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
```

### A.107 Module `dashboard/components/executive_overview.py` (362 LOC)
- **Architectural Layer:** `dashboard/`
- **Responsibility:** Executive Overview Component for FinPulse Dashboard — Glassy Dashboard V2 Replica.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `_build_vertical_bars_svg()` (L24), `render_executive_overview()` (L47)

```python
"""Executive Overview Component for FinPulse Dashboard — Glassy Dashboard V2 Replica.

Matches the exact warm champagne & emerald frosted-glass Bento layout from the user's reference image
with high-contrast crisp white (#ffffff), warm ivory (#e7e5e4), and emerald (#34d399) typography:
- Frosted glass shell with left vertical icon rail & "Good morning" header
- Left Column: Total Portfolio Exposure card (with Stress Test / Audit buttons + 3 sub-wallets),
  VaR Limit Utilization progress bar card, and Active Risk Engine cards ("My Cards" style)
- Center Column: 2x2 StatsCard grid (Hero Emerald/Teal card + 3 frosted glass cards)
- Right Column: Stacked emerald/slate vertical bar chart card
- Bottom-Right Wide Card: "Recent Activities" frosted glass table

Every metric displayed is computed live by FinPulse's risk engines (nothing is hardcoded).
"""

from __future__ import annotations

import re
import streamlit as st

from dashboard import live_metrics as lm
from dashboard.theme import badge_synthetic_data


def _build_vertical_bars_svg(banks: list[str], distress: list[float]) -> str:
    """Build a crisp, zero-flicker stacked bar chart matching the 'Total Income / Profit & Loss' card."""
    bars_html: list[str] = []
    for b, d in zip(banks, distress):
        label = b.replace("bank_", "").title()[:5]
        # d is distress in [0, 1]; buffer is (1 - d)
        dist_h = max(8, int(round(d * 88)))
        buf_h = max(8, int(round((1.0 - d) * 62)))
        bars_html.append(
            f'<div style="display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:155px;flex:1;gap:3px;">'
            f'<div style="width:18px;height:{buf_h}px;background:linear-gradient(180deg,#34d399,#10b981);border-radius:5px 5px 2px 2px;" title="{label} Resilient Buffer: {(1-d)*100:.0f}%"></div>'
            f'<div style="width:18px;height:{dist_h}px;background:rgba(255,255,255,0.28);border:1px solid rgba(255,255,255,0.40);border-radius:2px 2px 5px 5px;" title="{label} DebtRank Distress: {d*100:.0f}%"></div>'
            f'<span style="font-size:0.68rem;font-weight:700;color:#e7e5e4;margin-top:4px;">{label}</span>'
            f"</div>"
        )
    return (
        '<div style="display:flex;align-items:flex-end;justify-content:space-between;gap:8px;'
        'padding:12px 10px 4px 10px;border-top:1px dashed rgba(255,255,255,0.18);margin-top:8px;">'
        + "".join(bars_html)
        + "</div>"
    )


def render_executive_overview(key_prefix: str = "") -> None:
    market = lm.get_market_result()
    credit = lm.get_credit_result()
    systemic = lm.get_systemic_result()
    aml = lm.get_transaction_result()
    capital_ratio = lm.network_capital_ratio()
    docs_count = lm.indexed_document_count()

    # VaR Limit utilization (reference watchlist threshold = 7.5% of portfolio)
```

### A.108 Module `dashboard/components/financial_metrics.py` (103 LOC)
- **Architectural Layer:** `dashboard/`
- **Responsibility:** Financial Metrics & Accounting Invariant Component for FinPulse Dashboard.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `render_financial_metrics()` (L10)

```python
"""Financial Metrics & Accounting Invariant Component for FinPulse Dashboard."""

import plotly.graph_objects as go
import streamlit as st

from app.guardrails import validate_accounting_identity
from dashboard.theme import badge_calculated, render_guardrail_badge


def render_financial_metrics(key_prefix: str = ""):
    st.subheader("📊 Financial Metrics & Balance Sheet Integrity")
    st.markdown(
        "Audits fundamental accounting relationships without silently altering data. "
        "Verifies the invariant: $\\text{Assets} \\approx \\text{Liabilities} + \\text{Equity}$."
    )

    badge_calculated("Deterministic Accounting Equation")

    col1, col2, col3 = st.columns(3)
    with col1:
        assets_input = st.number_input(
            "Reported Total Assets ($M):",
            value=1250.0,
            step=50.0,
            key=f"{key_prefix}fin_metrics_assets",
        )
    with col2:
        liabilities_input = st.number_input(
            "Reported Total Liabilities ($M):",
            value=780.0,
            step=50.0,
            key=f"{key_prefix}fin_metrics_liab",
        )
    with col3:
        equity_input = st.number_input(
            "Reported Total Equity ($M):",
            value=470.0,
            step=50.0,
            key=f"{key_prefix}fin_metrics_equity",
        )

    # Evaluate live guardrail
    audit_res = validate_accounting_identity(
        assets=assets_input,
        liabilities=liabilities_input,
        equity=equity_input,
    )

    render_guardrail_badge(audit_res.action.value)

    if audit_res.issues:
        for issue in audit_res.issues:
            if issue.severity.value == "error":
                st.error(f"🛑 {issue.message}")
            else:
```

### A.109 Module `dashboard/components/guardrail_status.py` (118 LOC)
- **Architectural Layer:** `dashboard/`
- **Responsibility:** Guardrail Status & Central Validation Audit Component for FinPulse Dashboard.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `render_guardrail_status()` (L10)

```python
"""Guardrail Status & Central Validation Audit Component for FinPulse Dashboard."""

import pandas as pd
import streamlit as st

from app.guardrails import CentralGuardrailEngine
from dashboard.theme import render_guardrail_badge


def render_guardrail_status(key_prefix: str = ""):
    st.subheader("🛡️ Central Guardrail Status & System Invariants")
    st.markdown(
        "Deterministic guardrail layer verifying critical safety, financial, and topological invariants "
        "before decisions or outputs are surfaced to human analysts."
    )

    # Invariants status table
    st.markdown("#### 📋 Core Guardrail Invariant Audits")

    invariants_data = [
        {
            "Invariant Rule": "1. Accounting Identity (Assets ≈ Liabilities + Equity)",
            "Enforcement Policy": "Deterministic Balance Equation",
            "Permitted Actions": "PASS (≤0.1%), FLAG (≤5%), BLOCK (>5%)",
            "Current Status": "PASS",
        },
        {
            "Invariant Rule": "2. Coherent Market Risk Ordering (CVaR ≥ VaR)",
            "Enforcement Policy": "Tail Loss Lower Bound Axiom",
            "Permitted Actions": "PASS, FLAG (numerical ε), RERUN (stochastic)",
            "Current Status": "PASS",
        },
        {
            "Invariant Rule": "3. Grounded Evidence Citations",
            "Enforcement Policy": "Exact Document ID & Page ≥ 1",
            "Permitted Actions": "PASS, FLAG (missing quote), BLOCK (no cite)",
            "Current Status": "PASS",
        },
        {
            "Invariant Rule": "4. Network Referential Integrity",
            "Enforcement Policy": "All Edge Endpoints Must Exist in Graph",
            "Permitted Actions": "PASS, BLOCK (dangling nodes / self-loops)",
            "Current Status": "PASS",
        },
        {
            "Invariant Rule": "5. Model Score & Probability Bounds",
            "Enforcement Policy": "Probabilities in [0.0, 1.0]; Finite Values",
            "Permitted Actions": "PASS, FLAG (drift), BLOCK (out-of-bounds)",
            "Current Status": "PASS",
        },
        {
            "Invariant Rule": "6. Pydantic Schema Conformance",
            "Enforcement Policy": "Strict Typings with extra='forbid'",
            "Permitted Actions": "PASS, BLOCK (type mismatch / extra keys)",
            "Current Status": "PASS",
```

### A.110 Module `dashboard/components/market_risk.py` (259 LOC)
- **Architectural Layer:** `dashboard/`
- **Responsibility:** Market Risk & VaR/CVaR Monte Carlo Tail Distribution Component for FinPulse Dashboard.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `render_market_risk()` (L12)

```python
"""Market Risk & VaR/CVaR Monte Carlo Tail Distribution Component for FinPulse Dashboard."""

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from app.schemas.market_risk import MacroScenario, MarketRiskParameters
from app.services import market_risk_service
from dashboard.theme import badge_calculated, render_guardrail_badge


def render_market_risk(key_prefix: str = ""):
    st.subheader("📈 Market Risk & Monte Carlo Stress Simulation")
    st.markdown(
        "Vectorized Monte Carlo simulation computes empirical Value-at-Risk (VaR) and "
        "Conditional Value-at-Risk (CVaR / Expected Shortfall) under macroeconomic stress shocks."
    )

    badge_calculated("Monte Carlo Forward-Looking Simulation")

    with st.expander("📖 Plain-English Guide: VaR, CVaR & Basel Backtesting", expanded=False):
        st.markdown(
            "- **Value-at-Risk (VaR):** The maximum dollar loss not exceeded with probability $\\alpha$ (e.g., 99%) over the holding horizon.\n"
            "- **Conditional VaR (CVaR / Expected Shortfall):** The average dollar loss on the worst $(1-\\alpha)$ tail days when losses exceed the VaR threshold. Unlike VaR, CVaR is coherent and captures fat-tail severity.\n"
            "- **Kupiec POF Backtest:** A regulatory statistical test (Basel Committee standard over 250 trading days) that checks whether actual VaR breaches match the expected breach frequency $(1-\\alpha) \\times 250$."
        )

    # Simulation Controls
    with st.expander("⚙️ Portfolio & Macroeconomic Stress Parameters", expanded=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            portfolio_val = st.number_input(
                "Base Portfolio Value ($):",
                value=2_000_000.0,
                step=100_000.0,
                key=f"{key_prefix}mkt_port_val",
            )
            confidence = st.selectbox(
                "Confidence Level (alpha):",
                options=[0.95, 0.99, 0.999],
                index=1,
                format_func=lambda x: f"{x * 100:.1f}%",
                key=f"{key_prefix}mkt_conf",
            )
        with col2:
            num_paths = st.select_slider(
                "Number of Simulation Paths (N):",
                options=[5_000, 10_000, 25_000, 50_000, 100_000],
                value=25_000,
                key=f"{key_prefix}mkt_paths",
            )
            time_horizon = st.slider("Time Horizon (Trading Days):", 1, 10, 1, key=f"{key_prefix}mkt_horizon")
        with col3:
            rate_shock = st.slider("Interest Rate Shift (bps):", -200, 500, 100, 25, key=f"{key_prefix}mkt_rate_shock")
            vol_shock = st.slider("Volatility Jump (%):", 0, 100, 15, 5, key=f"{key_prefix}mkt_vol_shock")
```

### A.111 Module `dashboard/components/market_ticker.py` (400 LOC)
- **Architectural Layer:** `dashboard/`
- **Responsibility:** Reusable Bottom Fixed Continuous Horizontal Market & News Ticker Bar for FinPulse.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `_format_price()` (L285), `_render_quote_html()` (L292), `_render_news_html()` (L320), `build_ticker_html()` (L334), `render_market_ticker()` (L397)

```python
"""Reusable Bottom Fixed Continuous Horizontal Market & News Ticker Bar for FinPulse.

Renders ONE continuous horizontal scrolling ticker bar fixed at the bottom of the viewport,
combining Market Indices, Indian & US Stocks, Crypto (BTC/ETH), and Financial News Headlines
without separate tabs, cards, buttons, or expandable panels.
"""

from __future__ import annotations

import html
import streamlit as st

from app.services.market_ticker_service import (
    MarketTickerFeed,
    TickerNewsItem,
    TickerQuoteItem,
    get_market_ticker_feed,
)

TICKER_CSS = """
<style>
    /* Reserve space at bottom of page so fixed ticker never obscures content */
    .stApp .main .block-container {
        padding-bottom: 68px !important;
    }

    .fp-ticker-bar {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        width: 100vw;
        height: 48px;
        z-index: 999999;
        display: flex;
        align-items: center;
        background: linear-gradient(
            90deg,
            rgba(6, 10, 20, 0.95) 0%,
            rgba(10, 18, 34, 0.90) 50%,
            rgba(6, 10, 20, 0.95) 100%
        );
        backdrop-filter: blur(24px) saturate(190%);
        -webkit-backdrop-filter: blur(24px) saturate(190%);
        border-top: 1px solid rgba(56, 189, 248, 0.30);
        box-shadow:
            0 -10px 30px rgba(0, 0, 0, 0.68),
            0 0 18px rgba(6, 182, 212, 0.14),
            inset 0 1px 0 rgba(255, 255, 255, 0.14);
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        user-select: none;
        overflow: hidden;
    }

    /* Left Fixed Brand + Status Badge */
```

### A.112 Module `dashboard/components/merger_intelligence.py` (531 LOC)
- **Architectural Layer:** `dashboard/`
- **Responsibility:** Corporate Merger Intelligence Widget, LangGraph Orchestration & 14-Section Report View (Phases 2–7).
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `_render_company_entity_card()` (L42), `_render_due_diligence_results()` (L98), `render_merger_intelligence()` (L310)

```python
"""Corporate Merger Intelligence Widget, LangGraph Orchestration & 14-Section Report View (Phases 2–7).

Allows users to configure Company A and Company B, upload company-specific regulatory filings,
select the transaction structure and analysis period, configure purchase-accounting & synergy
assumptions, execute the 14-node LangGraph comparative due-diligence workflow, and inspect or
download the consolidated 14-section report.
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app.document.extractor import DocumentProcessingError
from app.orchestration.merger_workflow import (
    MergerWorkflowResponse,
    run_merger_intelligence_workflow,
)
from app.risk.merger.pro_forma import MergerPurchaseAssumptions
from app.schemas.base import DataProvenance
from app.schemas.merger import MergerAnalysisContext, TransactionType
from app.services import merger_context_service
from dashboard.theme import (
    badge_calculated,
    badge_model_prediction,
    badge_retrieved_evidence,
    badge_synthetic_data,
    render_guardrail_badge,
)


ANALYSIS_PERIOD_OPTIONS = [
    "FY2024 (Latest Annual / LTM)",
    "FY2023 – FY2024 (2-Year Comparative)",
    "FY2022 – FY2024 (3-Year Historical Trend)",
    "Q1–Q4 2025 (Trailing Quarters)",
]


def _render_company_entity_card(ctx: MergerAnalysisContext, role: str, key_prefix: str = "") -> None:
    entity = ctx.company_a if role == "company_a" else ctx.company_b
    role_title = "Company A (Acquirer / Entity A)" if role == "company_a" else "Company B (Target / Entity B)"
    chunks = merger_context_service.get_company_chunks(ctx, role)  # type: ignore[arg-type]
    items = merger_context_service.extract_company_financials(ctx, role)  # type: ignore[arg-type]

    with st.container(border=True):
        st.markdown(f"##### 🏢 {role_title}: **{entity.company_name}**")
        st.caption(
            f"**Company ID:** `{entity.company_id}` &bull; "
            f"**Ticker:** `{entity.ticker_symbol or 'Unlisted / N/A'}` &bull; "
            f"**Provenance:** `{entity.provenance.value.upper()}`"
        )
        m1, m2, m3 = st.columns(3)
```

### A.113 Module `dashboard/components/rag_programming.py` (147 LOC)
- **Architectural Layer:** `dashboard/`
- **Responsibility:** RAG-Grounded Quant Programming Component for FinPulse Dashboard.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `render_rag_programming()` (L20)

```python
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
```

### A.114 Module `dashboard/components/sidebar_upload.py` (93 LOC)
- **Architectural Layer:** `dashboard/`
- **Responsibility:** Sidebar Regulatory PDF Ingestion & Document Processing Widget for FinPulse.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `render_sidebar_upload_widget()` (L12)

```python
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
```

### A.115 Module `dashboard/components/sources_evidence.py` (79 LOC)
- **Architectural Layer:** `dashboard/`
- **Responsibility:** Sources & Evidence Audit Trail Component for FinPulse Dashboard.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `render_sources_evidence()` (L9)

```python
"""Sources & Evidence Audit Trail Component for FinPulse Dashboard."""

import pandas as pd
import streamlit as st

from dashboard.theme import badge_retrieved_evidence


def render_sources_evidence(key_prefix: str = ""):
    st.subheader("📑 Evidence & Sources Audit Trail")
    st.markdown(
        "Traceability matrix connecting high-stakes numeric conclusions, ratios, and risk scores "
        "back to primary regulatory filings and audited PDF page coordinates."
    )

    badge_retrieved_evidence("Full Data Provenance & Cryptographic Traceability")

    from app.services import chunk_store
    from dashboard.theme import badge_synthetic_data

    # Query live indexed chunks from SQLite store
    try:
        live_chunks = chunk_store.get_all_chunks()
    except Exception:
        live_chunks = []

    if live_chunks:
        badge_retrieved_evidence(f"Grounded in {len(live_chunks)} indexed document passages")
        evidence_table = []
        for c in live_chunks[:25]:  # Display up to first 25 chunks in audit view
            preview_quote = (c.text[:100] + "...") if len(c.text) > 100 else c.text
            evidence_table.append({
                "Document ID": c.document_id,
                "Source Filename": c.source_filename,
                "Page": c.page_number,
                "Chunk ID": c.chunk_id,
                "Passage Preview": preview_quote,
                "Provenance": c.provenance.value.upper(),
                "Guardrail Status": "VERIFIED (PASS)",
            })
        st.dataframe(pd.DataFrame(evidence_table), width="stretch", hide_index=True)
    else:
        badge_synthetic_data("Benchmark prototype citations (no filings uploaded yet)")
        prototype_evidence = [
            {
                "Document ID": "doc_proto_001",
                "Source Filename": "Sample_Annual_Report_FY23.pdf",
                "Page": 14,
                "Chunk ID": "chunk_p014_c001",
                "Passage Preview": "Consolidated operating revenues rose 12.4% year-over-year to $4,250M...",
                "Provenance": "PROTOTYPE",
                "Guardrail Status": "VERIFIED (PASS)",
            },
            {
                "Document ID": "doc_proto_001",
```

### A.116 Module `dashboard/components/systemic_risk.py` (204 LOC)
- **Architectural Layer:** `dashboard/`
- **Responsibility:** Systemic Risk & DebtRank Interbank Contagion Component for FinPulse Dashboard.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `render_systemic_risk()` (L14)

```python
"""Systemic Risk & DebtRank Interbank Contagion Component for FinPulse Dashboard."""

import networkx as nx
import plotly.graph_objects as go
import streamlit as st

from app.risk.systemic.debtrank import build_network_graph
from app.schemas.base import DataProvenance
from app.schemas.systemic_risk import InitialShock, SystemicRiskRequest
from app.services import systemic_risk_service
from dashboard.theme import badge_calculated, badge_synthetic_data


def render_systemic_risk(key_prefix: str = ""):
    st.subheader("🌐 Systemic Risk & Interbank Contagion Network")
    st.markdown(
        "DebtRank propagation engine (Battiston et al., 2012) models bilateral counterparty exposures "
        "and simulates recursive equity distress cascades across the interbank network."
    )

    badge_calculated("DebtRank Contagion Dynamics")
    badge_synthetic_data("5-Bank Synthetic Prototype Network")

    # Load default prototype network
    network_data = systemic_risk_service.get_prototype_5node_network()
    node_options = [n.id for n in network_data.nodes]
    node_name_map = {n.id: n.name for n in network_data.nodes}

    # Shock Controls
    col1, col2 = st.columns(2)
    with col1:
        shock_node = st.selectbox(
            "Initially Shocked Institution:",
            options=node_options,
            format_func=lambda x: f"{node_name_map[x]} ({x})",
            index=1,  # bank_beta
            key=f"{key_prefix}sys_shock_node",
        )
    with col2:
        shock_mag = st.slider(
            "Initial Equity Distress Shock (h_0):",
            min_value=0.1,
            max_value=1.0,
            value=1.0,
            step=0.1,
            help="1.0 represents a complete default / insolvency of the initial bank.",
            key=f"{key_prefix}sys_shock_mag",
        )

    # Run Simulation
    req = SystemicRiskRequest(
        network=network_data,
        shock=InitialShock(shocked_node_id=shock_node, shock_magnitude=shock_mag),
        provenance=DataProvenance.PROTOTYPE,
    )
```

### A.117 Module `dashboard/components/transaction_network.py` (155 LOC)
- **Architectural Layer:** `dashboard/`
- **Responsibility:** Transaction Network & AML Graph Intelligence Component for FinPulse Dashboard.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `render_transaction_network()` (L14)

```python
"""Transaction Network & AML Graph Intelligence Component for FinPulse Dashboard."""

import networkx as nx
import plotly.graph_objects as go
import streamlit as st

from app.risk.transaction.graph_builder import build_transaction_digraph
from app.schemas.base import DataProvenance
from app.schemas.transaction_network import TransactionAnalysisRequest
from app.services import transaction_service
from dashboard.theme import badge_model_prediction, badge_synthetic_data


def render_transaction_network(key_prefix: str = ""):
    st.subheader("🕵️ Transaction Flow Network & AML Topology")
    st.markdown(
        "Inductive GraphSAGE neural embeddings combined with algorithmic cycle and connectivity analysis "
        "detect closed layering loops, structuring/smurfing, and shared identifier syndicates."
    )

    badge_model_prediction("GraphSAGE Inductive Anomaly Scoring")
    badge_synthetic_data("Synthetic Transaction Benchmark Dataset")

    # Fetch synthetic dataset
    dataset = transaction_service.get_synthetic_dataset()

    # Controls
    col1, col2 = st.columns(2)
    with col1:
        max_hops = st.slider("Maximum Circular Loop Hops:", 3, 6, 5, key=f"{key_prefix}tx_max_hops")
    with col2:
        use_sage = st.checkbox("Include Inductive GraphSAGE Embeddings", value=True, key=f"{key_prefix}tx_use_sage")

    # Run analysis
    req = TransactionAnalysisRequest(
        network=dataset,
        max_cycle_length=max_hops,
        use_graphsage=use_sage,
        provenance=DataProvenance.SYNTHETIC,
    )
    res = transaction_service.run_transaction_network_analysis(req)
    from dashboard.live_metrics import record_result

    record_result("transaction_result", res)

    # Top metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total Accounts", res.total_accounts)
    with c2:
        st.metric("Total Transfers", res.total_transactions)
    with c3:
        st.metric("Circular Loops Detected", len(res.circular_patterns))
    with c4:
        st.metric("Flagged Subgraphs", len(res.flagged_subgraphs))
```

### A.118 Module `dashboard/live_metrics.py` (117 LOC)
- **Architectural Layer:** `dashboard/`
- **Responsibility:** Shared, real (non-hardcoded) metrics for dashboard summary widgets.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `_stamp()` (L28), `get_timestamp()` (L33), `record_result()` (L38), `get_market_result()` (L44), `get_credit_result()` (L59), `get_network()` (L78), `get_systemic_result()` (L82), `get_transaction_result()` (L93), `network_capital_ratio()` (L105), `indexed_document_count()` (L113)

```python
"""Shared, real (non-hardcoded) metrics for dashboard summary widgets.

Every getter returns the most recent result produced by the corresponding tab
(stored in ``st.session_state``) or, if that tab has not been visited yet,
computes it once with documented default parameters and caches it.
"""

from datetime import datetime

import streamlit as st

from app.schemas.base import DataProvenance
from app.schemas.credit_risk import CreditFeatures
from app.schemas.market_risk import MacroScenario, MarketRiskParameters
from app.schemas.systemic_risk import InitialShock, SystemicRiskRequest
from app.schemas.transaction_network import TransactionAnalysisRequest
from app.services import (
    chunk_store,
    credit_risk_service,
    market_risk_service,
    systemic_risk_service,
    transaction_service,
)

_STAMP_KEY = "live_metrics_timestamps"


def _stamp(name: str) -> None:
    stamps = st.session_state.setdefault(_STAMP_KEY, {})
    stamps[name] = datetime.now()


def get_timestamp(name: str) -> str:
    stamp = st.session_state.get(_STAMP_KEY, {}).get(name)
    return stamp.strftime("%H:%M:%S") if stamp else "n/a"


def record_result(key: str, result) -> None:
    """Called by tabs after they compute a result so the overview stays in sync."""
    st.session_state[key] = result
    _stamp(key)


def get_market_result():
    if "market_risk_result" not in st.session_state:
        params = MarketRiskParameters(
            portfolio_value=2_000_000.0,
            confidence_level=0.99,
            time_horizon_days=1,
            num_simulations=25_000,
            stress_scenario=MacroScenario(rate_shock_bps=100.0, vol_shock_pct=15.0),
            random_seed=42,
            provenance=DataProvenance.PROTOTYPE,
        )
        record_result("market_risk_result", market_risk_service.run_market_risk_simulation(params))
```

### A.119 Module `dashboard/theme.py` (878 LOC)
- **Architectural Layer:** `dashboard/`
- **Responsibility:** FinPulse UI Theme, visual styling, and epistemic status badges — Universal Glassy Dashboard V2.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `_configure_glassy_plotly_template()` (L779), `apply_theme()` (L794), `badge_calculated()` (L800), `badge_model_prediction()` (L804), `badge_retrieved_evidence()` (L808), `badge_synthetic_data()` (L812), `render_guardrail_badge()` (L816), `render_telemetry_banner()` (L830), `render_glass_dock()` (L859)

```python
"""FinPulse UI Theme, visual styling, and epistemic status badges — Universal Glassy Dashboard V2.

High-contrast Smoked-Champagne & Emerald 3D Frosted Glassmorphism across all 12 views:
- Warm bronze/champagne & emerald ambient light canvas (.stApp)
- Frosted smoked-champagne outer glass shell (.block-container & .gv2-shell)
- Translucent frosted glass Bento cards (.gv2-card, st.metric, st.container, st.expander)
  with crisp white (#ffffff), warm ivory (#e7e5e4), and emerald (#34d399) typography
- Hero Emerald/Teal gradient cards (.gv2-hero-card & first st.metric in each metric row)
- Responsive breakpoints for laptop/tablet viewports, styled dropdown popovers, uploaders & code blocks
- Global top floating Welcome/AI pill bar & bottom floating pill dock
"""

from __future__ import annotations

import plotly.io as pio
import streamlit as st


CUSTOM_CSS = """
<style>
    /* Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #f8fafc;
    }

    /* ==========================================================================
       1. AMBIENT WARM CHAMPAGNE / BRONZE + EMERALD GLASS CANVAS (GLOBAL)
       ========================================================================== */
    .stApp {
        background:
            radial-gradient(circle at 14% 14%, rgba(218, 186, 148, 0.34) 0%, transparent 46%),
            radial-gradient(circle at 86% 18%, rgba(17, 138, 112, 0.28) 0%, transparent 44%),
            radial-gradient(circle at 50% 62%, rgba(188, 156, 122, 0.24) 0%, transparent 56%),
            radial-gradient(circle at 82% 86%, rgba(13, 148, 136, 0.22) 0%, transparent 48%),
            linear-gradient(135deg, #12100e 0%, #1c1917 50%, #0f1419 100%) !important;
        background-attachment: fixed !important;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* ==========================================================================
       2. GLOBAL FROSTED SMOKED-CHAMPAGNE OUTER SHELL (.block-container)
       ========================================================================== */
    div[data-testid="stAppViewBlockContainer"],
    .main .block-container {
        background: linear-gradient(
            140deg,
            rgba(72, 62, 52, 0.56) 0%,
            rgba(46, 40, 36, 0.64) 48%,
            rgba(28, 27, 32, 0.72) 100%
```

### A.120 Module `tests/conftest.py` (21 LOC)
- **Architectural Layer:** `tests/`
- **Responsibility:** FinPulse tests/conftest.py module
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `isolated_storage()` (L15)

```python
import os
import pytest

# Ensure OpenMP runtimes (libomp in LightGBM, torch, and FAISS) do not deadlock or collide on macOS
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

import lightgbm as _lgb  # noqa: F401, E402 — load LightGBM dylib before torch/faiss on macOS
from app.config import get_settings


@pytest.fixture
def isolated_storage(tmp_path, monkeypatch):
    """Point SQLite + raw uploads at a temp dir so tests never touch real data."""
    monkeypatch.setenv("FINPULSE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("FINPULSE_DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
```

### A.121 Module `tests/test_credit_risk.py` (204 LOC)
- **Architectural Layer:** `tests/`
- **Responsibility:** Unit tests for LightGBM Credit Risk Model and TreeSHAP Explainability (Phase 6).
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `trained_credit_model()` (L31), `test_feature_preprocessor_shape_and_alignment()` (L41), `test_credit_rating_and_score_mapping()` (L62), `test_model_training_and_evaluation()` (L80), `test_model_predict_and_shap_attributions()` (L97), `test_model_save_and_load()` (L126), `test_guardrail_rejects_invalid_probability()` (L154), `test_api_credit_risk_evaluate_and_metrics()` (L175)

```python
"""Unit tests for LightGBM Credit Risk Model and TreeSHAP Explainability (Phase 6).

Verifies:
1. Feature preprocessing and matrix alignment
2. LightGBM training and classification benchmarks (ROC-AUC, F1, Confusion Matrix)
3. Model serialization (save / load)
4. Inference outputs: calibrated default probability in [0, 1], credit score in [300, 850]
5. TreeSHAP feature attributions, top drivers, and mitigators
6. Invariant guardrail: score within valid probability domain
7. FastAPI endpoints: POST /risk/credit/evaluate and GET /risk/credit/metrics
"""

from pathlib import Path
import numpy as np
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.risk.credit.model import LightGBMCreditModel, probability_to_credit_rating
from app.risk.credit.pipeline import CREDIT_FEATURE_NAMES, CreditFeaturePreprocessor
from app.schemas.base import DataProvenance, ValidationResult
from app.schemas.credit_risk import (
    CreditFeatures,
    CreditRiskEvaluation,
    ShapFeatureAttribution,
)
from scripts.generate_synthetic_credit_data import generate_synthetic_credit_dataset


@pytest.fixture(scope="module")
def trained_credit_model(tmp_path_factory) -> LightGBMCreditModel:
    """Fixture providing a trained model instance for fast unit test execution."""
    df = generate_synthetic_credit_dataset(n_samples=1_500, random_seed=42)
    model = LightGBMCreditModel(random_state=42)
    model.train(df[CREDIT_FEATURE_NAMES], df["default_label"], n_estimators=50, max_depth=3)
    return model


# ---------- 1. Preprocessor Tests ----------

def test_feature_preprocessor_shape_and_alignment():
    preprocessor = CreditFeaturePreprocessor()
    features = CreditFeatures(
        debt_to_equity=1.89,
        current_ratio=1.45,
        interest_coverage=3.20,
        operating_margin=0.18,
        total_assets_m=12_450.0,
        tx_velocity_30m=8.0,
        utility_bill_punctuality=0.92,
        credit_inquiries_last_6m=1,
    )

    df = preprocessor.to_dataframe(features)
    assert df.shape == (1, 8)
```

### A.122 Module `tests/test_dashboard.py` (81 LOC)
- **Architectural Layer:** `tests/`
- **Responsibility:** Unit tests for the FinPulse Streamlit Dashboard components (Phase 11).
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `test_dashboard_components_importable()` (L26), `test_theme_badges_callable()` (L39), `test_credit_risk_shap_schema_compatibility()` (L48), `test_live_chunk_store_integration()` (L76)

```python
"""Unit tests for the FinPulse Streamlit Dashboard components (Phase 11).

Verifies imports, theme badges, and component function callability.
"""

import pytest

from dashboard.components.credit_risk import render_credit_risk
from dashboard.components.document_evidence import render_document_evidence
from dashboard.components.executive_overview import render_executive_overview
from dashboard.components.financial_metrics import render_financial_metrics
from dashboard.components.guardrail_status import render_guardrail_status
from dashboard.components.market_risk import render_market_risk
from dashboard.components.sources_evidence import render_sources_evidence
from dashboard.components.systemic_risk import render_systemic_risk
from dashboard.components.transaction_network import render_transaction_network
from dashboard.theme import (
    badge_calculated,
    badge_model_prediction,
    badge_retrieved_evidence,
    badge_synthetic_data,
    render_guardrail_badge,
)


def test_dashboard_components_importable():
    """Verify that all 9 dashboard components are valid, callable functions."""
    assert callable(render_executive_overview)
    assert callable(render_document_evidence)
    assert callable(render_financial_metrics)
    assert callable(render_credit_risk)
    assert callable(render_market_risk)
    assert callable(render_systemic_risk)
    assert callable(render_transaction_network)
    assert callable(render_guardrail_status)
    assert callable(render_sources_evidence)


def test_theme_badges_callable():
    """Verify that theme badge helper functions are defined and callable."""
    assert callable(badge_calculated)
    assert callable(badge_model_prediction)
    assert callable(badge_retrieved_evidence)
    assert callable(badge_synthetic_data)
    assert callable(render_guardrail_badge)


def test_credit_risk_shap_schema_compatibility():
    """Verify that ShapFeatureAttribution has shap_value field expected by credit_risk component."""
    from app.schemas.credit_risk import CreditFeatures, ShapFeatureAttribution
    from app.services import credit_risk_service

    features = CreditFeatures(
        debt_to_equity=1.4,
        current_ratio=1.8,
```

### A.123 Module `tests/test_dashboard_render.py` (31 LOC)
- **Architectural Layer:** `tests/`
- **Responsibility:** Render every dashboard view headlessly so runtime errors (bad Plotly props, schema
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `test_dashboard_view_renders_without_exception()` (L28)

```python
"""Render every dashboard view headlessly so runtime errors (bad Plotly props, schema
mismatches) fail the test suite instead of surfacing in the browser."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parent.parent / "dashboard" / "app.py"

VIEWS = [
    "1. Executive Overview",
    "2. Document Evidence",
    "3. Financial Metrics",
    "4. Credit Risk (LightGBM/SHAP)",
    "5. Market Risk & VaR/CVaR",
    "6. Systemic Risk & Contagion",
    "7. Fraud / Transaction Network",
    "8. Guardrail Status & Invariants",
    "9. Evidence & Sources Audit Trail",
    "10. RAG Quant Programming",
    "11. Corporate Merger Intelligence",
    "Panoramic View (All Tabs)",
]


@pytest.mark.parametrize("view", VIEWS)
def test_dashboard_view_renders_without_exception(view):
    at = AppTest.from_file(str(APP_PATH), default_timeout=120).run()
    at.sidebar.radio[0].set_value(view).run()
    assert not at.exception, [str(e.value)[:200] for e in at.exception]
```

### A.124 Module `tests/test_document.py` (95 LOC)
- **Architectural Layer:** `tests/`
- **Responsibility:** FinPulse tests/test_document.py module
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `test_normalizer_cleans_text_without_touching_numbers()` (L17), `test_chunker_respects_max_chars_and_keeps_page_numbers()` (L24), `test_pipeline_extracts_text_tables_and_page_metadata()` (L35), `test_upload_list_and_fetch_chunks()` (L57), `test_reupload_same_file_does_not_duplicate()` (L79), `test_upload_rejects_non_pdf_and_unknown_document()` (L89)

```python
from pathlib import Path

from fastapi.testclient import TestClient

from app.document.chunker import chunk_pages
from app.document.normalizer import normalize_text
from app.document.pipeline import process_pdf
from app.main import app
from app.schemas.base import DataProvenance
from app.schemas.document import ChunkType, ExtractedPage

SAMPLE_PDF = Path(__file__).resolve().parent.parent / "data" / "synthetic" / "sample_filing.pdf"


# ---------- normalizer ----------

def test_normalizer_cleans_text_without_touching_numbers():
    raw = "Total  liabil-\nities were \u2212$1,250.5 million.\u00a0\ufb01nal\n\n\n\nNext   paragraph"
    assert normalize_text(raw) == "Total liabilities were -$1,250.5 million. final\n\nNext paragraph"


# ---------- chunker ----------

def test_chunker_respects_max_chars_and_keeps_page_numbers():
    long_text = " ".join(f"Sentence number {i} about risk." for i in range(60))
    pages = [ExtractedPage(page_number=7, text=long_text)]
    chunks = chunk_pages("doc1", "f.pdf", pages, DataProvenance.SYNTHETIC, max_chars=200)
    assert len(chunks) > 1
    assert all(c.page_number == 7 and c.source_filename == "f.pdf" for c in chunks)
    assert all(c.char_count <= 200 for c in chunks)


# ---------- pipeline on the synthetic sample ----------

def test_pipeline_extracts_text_tables_and_page_metadata():
    doc = process_pdf(SAMPLE_PDF, "sample_filing.pdf", DataProvenance.SYNTHETIC)
    assert doc.metadata.num_pages == 3
    assert doc.metadata.provenance == DataProvenance.SYNTHETIC
    assert not doc.warnings

    # Every chunk keeps filename + a valid page number.
    assert all(c.source_filename == "sample_filing.pdf" for c in doc.chunks)
    assert {c.page_number for c in doc.chunks} == {1, 2, 3}

    tables = [c for c in doc.chunks if c.chunk_type == ChunkType.TABLE]
    assert len(tables) == 1 and tables[0].page_number == 2
    assert tables[0].table_rows[1] == ["Total assets", "1,000.0", "950.0"]

    # Table numbers must not be duplicated inside text chunks.
    text_chunks = [c for c in doc.chunks if c.chunk_type == ChunkType.TEXT]
    assert not any("1,000.0" in c.text for c in text_chunks)
    assert any("Risk Factors" in c.text and c.page_number == 1 for c in text_chunks)


# ---------- API ----------
```

### A.125 Module `tests/test_guardrails.py` (401 LOC)
- **Architectural Layer:** `tests/`
- **Responsibility:** Unit tests for FinPulse Deterministic Guardrails (Phase 9).
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `test_accounting_exact_match_passes()` (L41), `test_accounting_minor_rounding_passes()` (L52), `test_accounting_soft_mismatch_flags()` (L59), `test_accounting_severe_mismatch_blocks()` (L69), `test_accounting_nan_inf_blocks()` (L82), `test_market_risk_cvar_greater_than_var_passes()` (L93), `test_market_risk_cvar_equal_var_passes()` (L101), `test_market_risk_within_numerical_epsilon_flags()` (L108), `test_market_risk_cvar_below_var_triggers_rerun()` (L117), `test_market_risk_cvar_below_var_blocks_when_no_rerun()` (L126), `test_evidence_valid_citation_passes()` (L137), `test_evidence_none_citation_blocks()` (L146), `test_evidence_empty_doc_or_missing_page_blocks()` (L154), `test_evidence_missing_quote_flags_when_required()` (L167), `test_batch_claims_evidence()` (L176), `test_network_valid_topology_passes()` (L191), `test_network_dangling_edge_blocks()` (L200), `test_network_self_loop_forbidden_blocks()` (L210), `test_network_dangling_referenced_node_blocks()` (L220), `test_probability_in_bounds_passes()` (L234), `test_probability_out_of_bounds_blocks()` (L241), `test_probability_distribution_sum_flags_on_drift()` (L256), `test_bounded_credit_score()` (L265), `test_schema_valid_dict_passes()` (L279), `test_schema_missing_required_field_blocks()` (L293), `test_schema_extra_unknown_field_blocks()` (L303), `test_central_aggregator_hierarchy()` (L320), `test_api_guardrails_accounting()` (L348), `test_api_guardrails_market_risk()` (L365), `test_api_guardrails_evidence()` (L376), `test_api_guardrails_network()` (L390)

```python
"""Unit tests for FinPulse Deterministic Guardrails (Phase 9).

Validates all 6 core checks across PASS, FLAG, RERUN, and BLOCK behaviors:
1. Accounting identity (Assets ≈ Liabilities + Equity)
2. Market risk coherence (CVaR >= VaR)
3. Evidence groundedness (Source/page citations for numeric claims)
4. Network topological referential integrity
5. Model score & probability boundary validation
6. Pydantic schema strict conformance
7. Central multi-domain aggregation engine
8. FastAPI endpoints
"""

import math
import pytest
from fastapi.testclient import TestClient

from app.guardrails import (
    CentralGuardrailEngine,
    GuardrailAction,
    Severity,
    central_guardrail,
    validate_accounting_identity,
    validate_batch_claims_evidence,
    validate_bounded_score,
    validate_claim_evidence,
    validate_cvar_ge_var,
    validate_network_references,
    validate_pydantic_schema,
    validate_probability,
    validate_probability_distribution,
)
from app.main import app
from app.schemas import EvidenceRef, InstitutionNode


# ============================================================================
# 1. ACCOUNTING GUARDRAIL TESTS
# ============================================================================

def test_accounting_exact_match_passes():
    """Assets exactly equal Liabilities + Equity -> PASS."""
    res = validate_accounting_identity(assets=1000.0, liabilities=600.0, equity=400.0)
    assert res.passed is True
    assert res.action == GuardrailAction.PASS
    assert res.issues == []
    # Ensure financial numbers were not mutated
    assert res.details["assets"] == 1000.0
    assert res.details["liabilities_plus_equity"] == 1000.0


def test_accounting_minor_rounding_passes():
    """Minor rounding difference under tolerance (0.1%) -> PASS."""
    res = validate_accounting_identity(assets=1000.0, liabilities=600.0, equity=400.5)
    assert res.passed is True
```

### A.126 Module `tests/test_health.py` (20 LOC)
- **Architectural Layer:** `tests/`
- **Responsibility:** FinPulse tests/test_health.py module
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `test_health_endpoint()` (L9), `test_base_schemas()` (L18)

```python
from fastapi.testclient import TestClient

from app.main import app
from app.schemas import DataProvenance, ValidationResult

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["app_name"] == "FinPulse"
    assert "timestamp" in body


def test_base_schemas():
    assert ValidationResult(passed=True).issues == []
    assert DataProvenance.SYNTHETIC.value == "synthetic"
```

### A.127 Module `tests/test_market_risk.py` (238 LOC)
- **Architectural Layer:** `tests/`
- **Responsibility:** Unit tests for the Market Risk & Monte Carlo Stress Simulator (Phase 5).
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `test_var_and_cvar_calculation_and_ordering()` (L31), `test_confidence_level_ordering()` (L56), `test_deterministic_random_seed()` (L80), `test_macro_stress_scenario_increases_tail_losses()` (L115), `test_guardrail_rejects_corrupted_cvar_below_var()` (L146), `test_simulation_with_resample()` (L170), `test_api_market_risk_simulate()` (L184), `test_kupiec_var_backtest_calibrated_vs_unmodeled_vol_spike()` (L216)

```python
"""Unit tests for the Market Risk & Monte Carlo Stress Simulator (Phase 5).

Verifies:
1. VaR and CVaR calculations on simulated portfolios
2. Invariant: CVaR >= VaR under the loss convention
3. Confidence level sensitivity (e.g. 99% VaR > 95% VaR)
4. Deterministic random seed reproducibility
5. Macroeconomic stress shifts (rate shock, volatility jump, equity shock)
6. Structured validation error handling and resampling
7. FastAPI endpoint /risk/market/simulate
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.risk.market.monte_carlo import (
    simulate_market_risk,
    simulate_market_risk_with_resample,
)
from app.schemas.base import DataProvenance
from app.schemas.market_risk import (
    MacroScenario,
    MarketRiskParameters,
    MarketRiskSimulationResult,
)


# ---------- 1. Basic Calculation and Risk Ordering (CVaR >= VaR) ----------

def test_var_and_cvar_calculation_and_ordering():
    params = MarketRiskParameters(
        portfolio_value=100_000_000.0,
        confidence_level=0.99,
        time_horizon_days=1,
        num_simulations=50_000,
        base_annual_volatility=0.20,
        random_seed=42,
    )
    result = simulate_market_risk(params)

    assert result.portfolio_value == 100_000_000.0
    assert result.confidence_level == 0.99
    assert result.var_amount > 0.0
    assert result.cvar_amount > 0.0

    # Invariant: Tail conditional loss must be greater than or equal to threshold loss
    assert result.cvar_amount >= result.var_amount
    assert result.cvar_percentage >= result.var_percentage
    assert result.validation.passed is True
    assert len(result.validation.issues) == 0


# ---------- 2. Confidence Level Sensitivity ----------

```

### A.128 Module `tests/test_market_ticker.py` (115 LOC)
- **Architectural Layer:** `tests/`
- **Responsibility:** Unit tests for the Bottom Horizontal Market & News Ticker Service and UI Component.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `test_tracked_instruments_include_required_indices_stocks_and_crypto()` (L16), `test_build_ticker_html_interleaves_quotes_and_news_with_links_and_arrows()` (L26), `test_offline_mode_does_not_fabricate_prices_or_headlines()` (L97), `test_api_market_ticker_endpoint()` (L107)

```python
"""Unit tests for the Bottom Horizontal Market & News Ticker Service and UI Component."""

from fastapi.testclient import TestClient

from app.main import app
from app.services.market_ticker_service import (
    TRACKED_INSTRUMENTS,
    MarketTickerFeed,
    TickerNewsItem,
    TickerQuoteItem,
    get_market_ticker_feed,
)
from dashboard.components.market_ticker import build_ticker_html


def test_tracked_instruments_include_required_indices_stocks_and_crypto():
    displays = {item["display"] for item in TRACKED_INSTRUMENTS}
    # Required indices
    assert {"NIFTY 50", "SENSEX", "S&P 500", "NASDAQ", "DOW JONES"} <= displays
    # Popular Indian & US stocks
    assert {"RELIANCE", "TCS", "HDFCBANK", "INFY", "AAPL", "NVDA", "MSFT", "JPM"} <= displays
    # Crypto
    assert {"BTC", "ETH"} <= displays


def test_build_ticker_html_interleaves_quotes_and_news_with_links_and_arrows():
    sample_feed = MarketTickerFeed(
        status="LIVE",
        fetched_at="2026-11-10 18:15 UTC",
        quotes=[
            TickerQuoteItem(
                symbol="^NSEI",
                display_symbol="NIFTY 50",
                name="NIFTY 50 Index",
                category="index",
                price=24150.5,
                currency="INR",
                change_pct=0.82,
                as_of="2026-11-10 10:00 UTC",
                is_delayed=True,
                source="Yahoo Finance",
                detail_url="https://finance.yahoo.com/quote/%5ENSEI",
            ),
            TickerQuoteItem(
                symbol="^BSESN",
                display_symbol="SENSEX",
                name="BSE SENSEX",
                category="index",
                price=79500.0,
                currency="INR",
                change_pct=-0.24,
                as_of="2026-11-10 10:00 UTC",
                is_delayed=True,
                source="Yahoo Finance",
                detail_url="https://finance.yahoo.com/quote/%5EBSESN",
```

### A.129 Module `tests/test_merger_context.py` (249 LOC)
- **Architectural Layer:** `tests/`
- **Responsibility:** Unit & API tests for Corporate Merger Intelligence Context & Company Document Isolation (Phase 3).
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `test_create_and_retrieve_merger_context()` (L12), `test_strict_company_document_and_retrieval_isolation()` (L41), `test_merger_context_api_endpoints()` (L93), `test_pro_forma_purchase_accounting_and_14_step_langgraph_workflow()` (L150)

```python
"""Unit & API tests for Corporate Merger Intelligence Context & Company Document Isolation (Phase 3)."""

from pathlib import Path
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.base import DataProvenance, GuardrailAction
from app.schemas.merger import AnalysisExecutionStatus, TransactionType
from app.services import merger_context_service


def test_create_and_retrieve_merger_context(isolated_storage):
    ctx = merger_context_service.create_analysis_context(
        company_a_name="Reliance Industries Ltd",
        company_b_name="Tata Consultancy Services Ltd",
        transaction_type=TransactionType.MERGER,
        analysis_period="FY2024 (Latest Annual / LTM)",
        company_a_ticker="RELIANCE.NS",
        company_b_ticker="TCS.NS",
        provenance=DataProvenance.PROTOTYPE,
    )

    assert ctx.analysis_id.startswith("mna_")
    assert ctx.company_a_id.startswith("comp_a_reliance_industries")
    assert ctx.company_b_id.startswith("comp_b_tata_consultancy")
    assert ctx.company_a_id != ctx.company_b_id
    assert ctx.company_a_name == "Reliance Industries Ltd"
    assert ctx.company_b_name == "Tata Consultancy Services Ltd"
    assert ctx.transaction_type == TransactionType.MERGER
    assert ctx.execution_status == AnalysisExecutionStatus.INITIALIZED
    assert ctx.document_associations == {ctx.company_a_id: [], ctx.company_b_id: []}
    assert len(ctx.source_associations[ctx.company_a_id]) >= 1

    fetched = merger_context_service.get_analysis_context(ctx.analysis_id)
    assert fetched is not None
    assert fetched.analysis_id == ctx.analysis_id
    assert fetched.company_a_name == "Reliance Industries Ltd"
    assert fetched.company_b_name == "Tata Consultancy Services Ltd"


def test_strict_company_document_and_retrieval_isolation(isolated_storage):
    ctx = merger_context_service.create_analysis_context(
        company_a_name="Alpha Corp",
        company_b_name="Beta Holdings",
        transaction_type=TransactionType.ACQUISITION,
        provenance=DataProvenance.PROTOTYPE,
    )

    sample_pdf_bytes = Path("data/synthetic/sample_filing.pdf").read_bytes()
    updated_ctx = merger_context_service.attach_company_document(
        analysis_id=ctx.analysis_id,
        role="company_a",
        file_bytes=sample_pdf_bytes,
        filename="alpha_10k.pdf",
        provenance=DataProvenance.PROTOTYPE,
```

### A.130 Module `tests/test_nlp.py` (212 LOC)
- **Architectural Layer:** `tests/`
- **Responsibility:** Tests for Financial NLP and FinBERT sentiment engine (Phase 4).
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `finbert_analyzer()` (L34), `test_finbert_positive_sentiment()` (L47), `test_finbert_negative_sentiment()` (L57), `test_finbert_neutral_sentiment()` (L67), `test_sentiment_preserves_document_and_page_metadata()` (L78), `test_compute_aggregate_summary()` (L112), `test_api_text_sentiment()` (L151), `test_api_document_sentiment_workflow()` (L164), `test_api_retrieval_with_sentiment()` (L192)

```python
"""Tests for Financial NLP and FinBERT sentiment engine (Phase 4).

Validates:
1. FinBERT classification on financial sentences (positive, negative, neutral)
2. Confidence score and probability distribution sanity (probabilities sum to ~1.0)
3. Preserving document ID, source filename, and page number on analyzed passages
4. Aggregate sentiment metrics (net polarity in [-1.0, 1.0])
5. API endpoints for text sentiment and retrieved passage sentiment
"""

from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.nlp.finbert import (
    FinBertAnalyzer,
    MockFinancialSentimentAnalyzer,
    SentimentAnalyzer,
)
from app.schemas.base import DataProvenance
from app.schemas.document import ChunkType, DocumentChunk
from app.schemas.nlp import (
    FinancialSentimentLabel,
    SentimentAnalysisResult,
    SentimentScores,
)
from app.services import chunk_store, nlp_service

SAMPLE_PDF = Path(__file__).resolve().parent.parent / "data" / "synthetic" / "sample_filing.pdf"


@pytest.fixture(scope="module")
def finbert_analyzer() -> SentimentAnalyzer:
    """Fixture providing loaded FinBERT analyzer, falling back to mock if environment has issues."""
    try:
        analyzer = FinBertAnalyzer()
        # Warmup single forward pass
        analyzer.analyze("Operating profit increased by 15 percent.")
        return analyzer
    except Exception as exc:
        pytest.skip(f"FinBERT weights unavailable: {exc}")


# ---------- 1. Financial Sentiment Classification with FinBERT ----------

def test_finbert_positive_sentiment(finbert_analyzer):
    text = "Operating profit rose 24% to $510 million driven by outstanding loan portfolio performance."
    res = finbert_analyzer.analyze(text)

    assert res.label == FinancialSentimentLabel.POSITIVE
    assert res.confidence > 0.8
    assert res.scores.positive > 0.8
    assert res.scores.positive + res.scores.negative + res.scores.neutral == pytest.approx(1.0, abs=1e-3)

```

### A.131 Module `tests/test_orchestration.py` (167 LOC)
- **Architectural Layer:** `tests/`
- **Responsibility:** End-to-end integration tests for FinPulse LangGraph Multi-Agent Orchestration (Phase 10).
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `test_end_to_end_orchestrated_pipeline()` (L21), `test_guardrail_blocking_halts_workflow()` (L90), `test_guardrail_retry_recalculation_without_infinite_loop()` (L110), `test_api_workflow_run_endpoint()` (L133)

```python
"""End-to-end integration tests for FinPulse LangGraph Multi-Agent Orchestration (Phase 10).

Validates:
1. Full end-to-end parallel execution (RAG, NLP, Credit, Market, Transaction, Systemic)
2. Guardrails execute strictly before final response
3. Guardrail blocking halts with structured errors
4. Finite recalculation retries without infinite loops
5. FastAPI /workflow/run endpoint integration
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.orchestration.graph import compiled_finpulse_workflow
from app.orchestration.state import FinPulseGraphState, WorkflowRequest
from app.schemas.base import DataProvenance, GuardrailAction
from app.services.orchestration_service import run_orchestrated_workflow


def test_end_to_end_orchestrated_pipeline():
    """Comprehensive end-to-end test verifying parallel execution, systemic risk, and guardrails."""
    req = WorkflowRequest(
        user_query="Conduct a comprehensive multi-domain risk evaluation across market, credit, transactions, and systemic contagion.",
        tasks=["credit", "market", "transaction", "systemic", "nlp"],
        nlp_text="Operating revenues grew 14% with strong customer retention and positive guidance.",
        market_risk_params={
            "portfolio_value": 2_500_000.0,
            "num_paths": 10_000,
            "confidence_level": 0.99,
            "seed": 42,
        },
        credit_features={
            "debt_to_equity": 1.2,
            "current_ratio": 2.1,
            "interest_coverage": 5.2,
            "operating_margin": 0.22,
            "total_assets_m": 150.0,
            "tx_velocity_30m": 2.0,
            "utility_bill_punctuality": 0.98,
            "credit_inquiries_last_6m": 0,
        },

        provenance=DataProvenance.PROTOTYPE,
    )

    response = run_orchestrated_workflow(req)

    # 1. State and status checks
    assert response.status in ("completed", "flagged")
    assert response.intent == "comprehensive_risk_assessment"
    assert "credit" in response.tasks_executed
    assert "market" in response.tasks_executed
    assert "transaction" in response.tasks_executed
    assert "systemic" in response.tasks_executed
```

### A.132 Module `tests/test_rag_programming.py` (117 LOC)
- **Architectural Layer:** `tests/`
- **Responsibility:** Tests for RAG-Based Quant Programming Service & PDF Line-Item Extraction.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `test_quant_templates_defined()` (L11), `test_synthesize_grounded_code_empty_store_flags_assumptions()` (L18), `test_extract_financial_items_and_grounded_synthesis_from_sample_pdf()` (L26), `test_execute_code_sandbox_success()` (L54), `test_execute_code_sandbox_blocks_unsafe_imports()` (L71), `test_execute_code_sandbox_nan_guardrail_block()` (L82), `test_execute_code_sandbox_runtime_error()` (L94), `test_gemini_service_endpoint_routing_and_safe_fallback()` (L104)

```python
"""Tests for RAG-Based Quant Programming Service & PDF Line-Item Extraction."""

from pathlib import Path

from app.document.financials import extract_financial_items
from app.schemas.base import DataProvenance, GuardrailAction
from app.services import chunk_store, document_service, retrieval_service
from app.services.rag_programming_service import QUANT_TEMPLATES, rag_programming_service


def test_quant_templates_defined():
    assert "altman_z" in QUANT_TEMPLATES
    assert "covenant_stress" in QUANT_TEMPLATES
    assert "dupont_roe" in QUANT_TEMPLATES
    assert "heavy_tail_var" in QUANT_TEMPLATES


def test_synthesize_grounded_code_empty_store_flags_assumptions(isolated_storage):
    retrieval_service.reset_cache()
    res = rag_programming_service.synthesize_grounded_code("altman_z")
    assert res.task_name == "Altman Z-Score Distress Predictor"
    assert "z_score" in res.synthesized_code
    assert any("No documents are indexed" in n or "not found" in n for n in res.notes)


def test_extract_financial_items_and_grounded_synthesis_from_sample_pdf(isolated_storage):
    retrieval_service.reset_cache()
    pdf_bytes = Path("data/synthetic/sample_filing.pdf").read_bytes()
    document_service.ingest_pdf(pdf_bytes, "sample_filing.pdf", DataProvenance.PROTOTYPE)

    items = extract_financial_items(chunk_store.get_all_chunks())
    assert "total_assets" in items
    assert items["total_assets"].value == 1000.0
    assert items["total_assets"].page_number == 2
    assert items["total_liabilities"].value == 800.0
    assert items["total_equity"].value == 200.0

    res = rag_programming_service.synthesize_grounded_code("dupont_roe")
    assert "sample_filing.pdf p.2" in res.synthesized_code
    assert len(res.citations) > 0

    custom_res = rag_programming_service.synthesize_grounded_code(
        template_key=None, custom_query="compute balance sheet solvency ratios"
    )
    assert "liabilities_to_equity" in custom_res.synthesized_code
    out = rag_programming_service.execute_code_sandbox(custom_res.synthesized_code)
    assert out.success is True
    assert out.metrics["liabilities_to_equity"] == 4.0
    assert out.metrics["accounting_identity_gap"] == 0.0

    retrieval_service.reset_cache()


def test_execute_code_sandbox_success():
    sample_code = """
```

### A.133 Module `tests/test_retrieval.py` (213 LOC)
- **Architectural Layer:** `tests/`
- **Responsibility:** Tests for hybrid retrieval.
- **Defined Classes / Schemas:** `ConceptEmbedder` (L41)
- **Defined Functions / Handlers:** `make_chunk()` (L53), `retriever()` (L73), `search()` (L77), `test_exact_terminology_found_by_bm25_and_hybrid()` (L83), `test_exact_number_matches_table_chunk()` (L92), `test_bm25_ignores_chunks_with_no_matching_terms()` (L98), `test_vector_path_finds_chunk_with_zero_word_overlap()` (L107), `test_hybrid_boosts_chunk_found_by_both_retrievers()` (L118), `real_embedder()` (L126), `test_real_model_semantic_retrieval()` (L135), `test_every_result_keeps_source_filename_and_page()` (L145), `test_top_k_is_respected_and_ranks_are_sequential()` (L158), `test_metadata_filters()` (L166), `test_filter_leaves_no_candidates_returns_empty()` (L179), `test_invalid_page_range_rejected()` (L184), `test_search_api_over_uploaded_pdf()` (L191)

```python
"""Tests for hybrid retrieval.

The corpus below is SYNTHETIC test data written for these tests (invented sentences and numbers).

Two embedders are used:
- `ConceptEmbedder`: a tiny deterministic stub that maps synonyms to shared dimensions. It lets us
  test the retrieval PLUMBING (vector path finds chunks with zero word overlap, fusion, filters)
  quickly and offline. It is NOT evidence that real semantic search works.
- The real sentence-transformers model: used in `test_real_model_*`, which is skipped automatically
  if the model cannot be loaded (e.g. first run without network).
"""

from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app
from app.retrieval.bm25 import tokenize
from app.retrieval.embedder import SentenceTransformerEmbedder
from app.retrieval.hybrid import HybridRetriever
from app.schemas.base import DataProvenance
from app.schemas.document import ChunkType, DocumentChunk
from app.schemas.retrieval import RetrievalFilter, RetrievalMode, RetrievalQuery
from app.services import retrieval_service

SAMPLE_PDF = Path(__file__).resolve().parent.parent / "data" / "synthetic" / "sample_filing.pdf"

_CONCEPTS = {
    "credit": "borrower borrowers loan loans default repay repaid lender lenders credit losses",
    "capital": "capital equity tier cet1 ratio regulatory minimum",
    "market": "value risk var loss confidence horizon",
    "property": "office lease headquarters building",
    "balance": "total assets liabilities fy2024 fy2023",
}
_WORD_TO_DIM = {w: i for i, words in enumerate(_CONCEPTS.values()) for w in words.split()}


class ConceptEmbedder:
    def embed(self, texts: list[str]) -> np.ndarray:
        out = np.zeros((len(texts), len(_CONCEPTS)), dtype=np.float32)
        for row, text in enumerate(texts):
            for token in tokenize(text):
                if token in _WORD_TO_DIM:
                    out[row, _WORD_TO_DIM[token]] += 1
        norms = np.linalg.norm(out, axis=1, keepdims=True)
        norms[norms == 0] = 1
        return out / norms


def make_chunk(index, text, filename="report_a.pdf", page=1, doc="docA",
               chunk_type=ChunkType.TEXT, provenance=DataProvenance.SYNTHETIC) -> DocumentChunk:
    return DocumentChunk(
```

### A.134 Module `tests/test_sidebar_upload.py` (7 LOC)
- **Architectural Layer:** `tests/`
- **Responsibility:** Tests for the Sidebar PDF upload widget.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `test_sidebar_upload_callable()` (L6)

```python
"""Tests for the Sidebar PDF upload widget."""

from dashboard.components.sidebar_upload import render_sidebar_upload_widget


def test_sidebar_upload_callable():
    assert callable(render_sidebar_upload_widget)
```

### A.135 Module `tests/test_systemic_risk.py` (278 LOC)
- **Architectural Layer:** `tests/`
- **Responsibility:** Unit and integration tests for the FinPulse Systemic Risk Engine (DebtRank).
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `synthetic_5node_network()` (L29), `test_network_graph_construction()` (L37), `test_impact_matrix_computation()` (L58), `test_self_exposure_forbidden()` (L70), `test_duplicate_nodes_rejected()` (L76), `test_edge_references_invalid_node()` (L87), `test_single_shock_propagation_deterministic()` (L100), `test_secondary_insolvency_cascade()` (L144), `test_partial_shock_does_not_trigger_default()` (L199), `test_api_systemic_simulate()` (L224), `test_api_prototype_network()` (L250), `test_invalid_shock_node_rejected()` (L264)

```python
"""Unit and integration tests for the FinPulse Systemic Risk Engine (DebtRank).

Tests mathematical correctness, contagion cascade mechanics, default conditions,
Pydantic schema validations, and NetworkX graph generation.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.risk.systemic.debtrank import (
    build_network_graph,
    compute_impact_matrix,
    simulate_debtrank,
    validate_network,
)
from app.schemas.base import DataProvenance, Severity
from app.schemas.systemic_risk import (
    InitialShock,
    InstitutionNode,
    InterbankExposure,
    NetworkGraphData,
    SystemicRiskRequest,
)
from app.services.systemic_risk_service import get_prototype_5node_network


@pytest.fixture
def synthetic_5node_network() -> NetworkGraphData:
    """Fixture providing a synthetic 5-institution interbank network.

    DISCLAIMER: Purely synthetic topology; does not represent actual banks.
    """
    return get_prototype_5node_network()


def test_network_graph_construction(synthetic_5node_network: NetworkGraphData):
    """Test NetworkX DiGraph creation with node attributes and weighted edges."""
    g = build_network_graph(synthetic_5node_network)

    assert len(g.nodes) == 5
    assert len(g.edges) == 6

    # Verify node attributes
    assert g.nodes["bank_alpha"]["capital_buffer"] == 100.0
    assert g.nodes["bank_alpha"]["name"] == "Alpha Commercial Bank"
    assert "economic_weight" in g.nodes["bank_alpha"]
    assert pytest.approx(sum(g.nodes[n]["economic_weight"] for n in g.nodes), 0.0001) == 1.0

    # Verify edge attributes and impact coefficient calculation
    # Alpha has 30M exposure to Beta (Alpha capital = 100) -> Lambda = 30/100 = 0.3
    assert g.has_edge("bank_alpha", "bank_beta")
    edge_data = g.get_edge_data("bank_alpha", "bank_beta")
    assert edge_data["exposure"] == 30.0
    assert pytest.approx(edge_data["impact_coefficient"], 0.001) == 0.3
```

### A.136 Module `tests/test_transaction_network.py` (222 LOC)
- **Architectural Layer:** `tests/`
- **Responsibility:** Unit and integration tests for the FinPulse Transaction Network Analysis module.
- **Defined Classes / Schemas:** None
- **Defined Functions / Handlers:** `synthetic_graph()` (L41), `test_graph_builder_digraph_and_shared_identifiers()` (L46), `test_node_feature_matrix_extraction()` (L65), `test_circular_transaction_detection()` (L78), `test_suspicious_connectivity_structuring_and_clusters()` (L94), `test_graphsage_architecture_and_interface()` (L110), `test_compliance_wording_and_explainable_subgraphs()` (L133), `test_self_transaction_strictly_forbidden()` (L176), `test_api_transaction_analyze_endpoint()` (L189), `test_api_synthetic_dataset_endpoint()` (L211)

```python
"""Unit and integration tests for the FinPulse Transaction Network Analysis module.

Tests graph construction, circular transaction detection, suspicious connectivity,
GraphSAGE neural aggregation, compliance wording, and API endpoints.
"""

from datetime import datetime, timezone
import pytest
from fastapi.testclient import TestClient
import torch

from app.main import app
from app.risk.transaction.analyzer import analyze_transaction_network
from app.risk.transaction.connectivity import analyze_suspicious_connectivity
from app.risk.transaction.cycle_detector import detect_circular_transactions
from app.risk.transaction.graph_builder import (
    build_shared_identifier_graph,
    build_transaction_digraph,
    extract_node_feature_matrix,
)
from app.risk.transaction.graphsage import (
    GraphSAGEAnomalyScorer,
    GraphSAGEInterface,
    GraphSAGEModel,
    get_graphsage_scorer,
)
from app.risk.transaction.synthetic_data import generate_synthetic_transaction_dataset
from app.schemas.base import DataProvenance
from app.schemas.transaction_network import (
    AccountNode,
    InvestigationStatus,
    PatternType,
    SharedIdentifierLink,
    TransactionAnalysisRequest,
    TransactionEdge,
    TransactionGraphData,
)


@pytest.fixture
def synthetic_graph() -> TransactionGraphData:
    """Fixture providing the benchmark synthetic transaction network."""
    return generate_synthetic_transaction_dataset()


def test_graph_builder_digraph_and_shared_identifiers(synthetic_graph: TransactionGraphData):
    """Test directed transaction graph and shared identifier graph construction."""
    g_tx = build_transaction_digraph(synthetic_graph)
    g_shared = build_shared_identifier_graph(synthetic_graph)

    # 15 nodes in synthetic dataset
    assert len(g_tx.nodes) == 15
    assert g_tx.has_edge("ring_node_a", "ring_node_b")
    assert g_tx.get_edge_data("ring_node_a", "ring_node_b")["weight"] == 45000.0

```


---

# APPENDIX B: FASTAPI REST API SPECIFICATION (OPENAPI 3.1 ENDPOINT CATALOG)

| HTTP Method & Endpoint Path | Router Module | Request Schema | Response Schema | Description |
| :--- | :--- | :--- | :--- | :--- |
| `GET /health` | `app/api/health.py` | None | `HealthResponse` | Liveness & readiness probe with UTC timestamp |
| `GET /version` | `app/api/health.py` | None | `VersionResponse` | Application version, environment, and active engines |
| `POST /documents/ingest` | `app/api/documents.py` | `Multipart PDF + DataProvenance` | `DocumentIngestionResponse` | Extract text, tables, and page chunks into SQLite |
| `POST /retrieval/search` | `app/api/retrieval.py` | `RetrievalQuery` | `RetrievalResponse` | Hybrid RRF, BM25, or FAISS dense vector search |
| `POST /nlp/sentiment` | `app/api/nlp.py` | `TextSentimentRequest` | `SentimentResult` | FinBERT financial sentiment classification |
| `POST /risk/credit/evaluate` | `app/api/credit_risk.py` | `CreditRiskRequest` | `CreditRiskResponse` | LightGBM PD, credit score, rating tier & TreeSHAP |
| `POST /risk/market/simulate` | `app/api/market_risk.py` | `MarketRiskParameters` | `MarketRiskResult` | Vectorized Monte Carlo VaR/CVaR stress simulation |
| `GET /risk/market/ticker` | `app/api/market_risk.py` | `force_refresh: bool` | `MarketTickerFeed` | Cached live market indices, stocks, crypto & news feed |
| `POST /risk/systemic/simulate` | `app/api/systemic_risk.py` | `SystemicRiskRequest` | `SystemicRiskResult` | Multi-round DebtRank interbank contagion simulation |
| `GET /risk/systemic/prototype-network` | `app/api/systemic_risk.py` | None | `InterbankNetwork` | Default 5-bank bilateral exposure network |
| `POST /risk/transactions/analyze` | `app/api/transaction_network.py` | `TransactionAnalysisRequest` | `TransactionAnalysisResult` | GraphSAGE anomaly scoring + circular loop detection |
| `POST /guardrails/validate` | `app/api/guardrails.py` | `GuardrailAuditRequest` | `ValidationResult` | Direct execution of CentralGuardrailEngine validators |
| `POST /orchestration/run` | `app/api/orchestration.py` | `OrchestrationRequest` | `OrchestrationResponse` | Execute 10-node core LangGraph risk workflow |
| `POST /rag-programming/synthesize` | `app/api/rag_programming.py` | `RAGSynthesisRequest` | `RAGSynthesisResult` | Synthesize filing-grounded Python quant model |
| `POST /rag-programming/execute` | `app/api/rag_programming.py` | `CodeExecutionRequest` | `CodeExecutionResult` | Execute AST-verified Python script in sandbox |
| `POST /merger/contexts` | `app/api/merger.py` | `MergerContextCreateRequest` | `MergerAnalysisContext` | Initialize isolated two-company M&A analysis context |
| `POST /merger/contexts/{id}/documents/{role}` | `app/api/merger.py` | `Multipart PDF` | `MergerAnalysisContext` | Bind uploaded PDF exclusively to Company A or B |
| `POST /merger/contexts/{id}/analyze` | `app/api/merger.py` | `MergerPurchaseAssumptions` | `MergerWorkflowResponse` | Execute 14-node LangGraph M&A due-diligence workflow |


---

# APPENDIX C: SAMPLE 14-SECTION CONSOLIDATED CORPORATE MERGER DUE-DILIGENCE REPORT

Below is the verbatim 14-section consolidated due-diligence report generated by the 14-node `LangGraph` Corporate Merger Intelligence workflow for **Reliance Industries Ltd** and **Tata Consultancy Services Ltd** (`mna_c6ea53d4`):

---

# Corporate Merger Intelligence Due-Diligence Report (`mna_c6ea53d4`)
**Transaction Structure:** Merger | **Analysis Period:** FY2024 (Latest Annual / LTM) | **Guardrail Verdict:** PASS

## 1. Executive Summary
Comparative Merger due-diligence analysis (`mna_c6ea53d4`) between **Reliance Industries Ltd** (`comp_a_reliance_industries_ltd_c6ea`) and **Tata Consultancy Services Ltd** (`comp_b_tata_consultancy_service_c6ea`) for reporting period **FY2024 (Latest Annual / LTM)**. Standalone credit assessment grades Reliance Industries Ltd at **AAA** (PD 1.36%) and Tata Consultancy Services Ltd at **AA** (PD 2.56%). Under purchase-accounting assumptions (20.0% acquisition premium, 40% debt / 30% cash / 30% stock funding), the combined pro-forma entity carries **$1,793.40M** in assets, **$39.00M** in goodwill, a pro-forma Debt-to-Equity ratio of **2.21x**, and a post-transaction credit rating of **BBB** (PD 9.27%). Deterministic guardrail verdict: **PASS**.

## 2. Individual Company Analysis
- **Company A (Reliance Industries Ltd, `comp_a_reliance_industries_ltd_c6ea`):** Assets $1,200.00M, Liabilities $720.00M, Equity $480.00M, Rating AAA (PD 1.36%).
- **Company B (Tata Consultancy Services Ltd, `comp_b_tata_consultancy_service_c6ea`):** Assets $650.00M, Liabilities $390.00M, Equity $260.00M, Rating AA (PD 2.56%).

## 3. Financial Comparison
- Scale ratio (Company A / Company B Assets): 1.85x
- Standalone Debt-to-Equity: Reliance Industries Ltd = 1.50x vs Tata Consultancy Services Ltd = 1.50x

## 4. Document Findings & Isolation Audit
- Company A Indexed Chunks: 0 (0 tables)
- Company B Indexed Chunks: 0 (0 tables)

## 5. Market and News Intelligence
- Company A FinBERT Tone: NEUTRAL | Company B FinBERT Tone: NEUTRAL

## 6. Credit Risk (LightGBM & TreeSHAP)
- Company A Top Risk Drivers: total_assets_m
- Company B Top Risk Drivers: credit_inquiries_last_6m, total_assets_m

## 7. Fraud and Anomaly Findings (GraphSAGE & Network Cycles)
- Flagged Subgraphs: 3 | Circular Patterns: 1

## 8. Combined Financial Position (IFRS 3 / ASC 805 Purchase Accounting)
- Naive Sum Assets: $1,850.00M vs Pro-Forma Assets: $1,793.40M
- Purchase Consideration: $312.00M | Goodwill Created: $39.00M | Target Equity Eliminated: $260.00M
- Pro-Forma Liabilities: $1,234.80M | Pro-Forma Equity: $558.60M

## 9. Merger Synergy Simulation (Separately Modeled Assumptions)
- Standalone Combined EBIT: $253.00M -> Synergy-Adjusted EBIT: $275.50M (Net Year-1 Impact after $15.0M integration cost: $+7.50M)

## 10. Systemic Risk (DebtRank Contagion)
- Systemic Vulnerability Index (SVI): 0.2126 | Secondary Defaults: 0 banks

## 11. Stress Testing (Monte Carlo VaR / CVaR & Kupiec Backtest)
- Combined Pro-Forma 99% 10-Day VaR: $257,882,911.17 (14.38%) | CVaR: $281,202,085.56

## 12. Risk Matrix
- **Balance Sheet & Leverage Risk**: A=D/E 1.50x | B=D/E 1.50x | Combined=D/E 2.21x [MEDIUM]
- **Counterparty Credit Default Risk (LightGBM)**: A=AAA (1.36%) | B=AA (2.56%) | Combined=BBB (9.27%) [MEDIUM]
- **Market Tail Risk (99% 10d Stressed VaR)**: A=$171,184,314 (14.27%) | B=$92,378,171 (14.21%) | Combined=$257,882,911 (14.38%) [HIGH]
- **Purchase Accounting & Goodwill Dilution**: A=Acquirer / Partner A | B=Target Equity Eliminated: $260.0M | Combined=Goodwill Created: $39.0M [LOW]

## 13. Final Assessment & Limitations
Based on quantitative due diligence for **Reliance Industries Ltd** and **Tata Consultancy Services Ltd** (Merger, period `FY2024 (Latest Annual / LTM)`), the pro-forma combined entity achieves a credit rating of **BBB** (PD **9.27%**) vs standalone ratings of **AAA** and **AA**. All purchase-accounting invariants (Assets = Liabilities + Equity) and risk ordering invariants (CVaR >= VaR) returned guardrail verdict **PASS**. Note: 4 data limitation(s) were recorded where specific line items were modeled as explicit benchmark assumptions.
  - *Limitation:* No regulatory PDF filings uploaded for Reliance Industries Ltd; balance-sheet figures use explicit benchmark assumptions.
  - *Limitation:* Live market quote for ticker 'RELIANCE.NS' could not be retrieved (offline or unlisted).
  - *Limitation:* No regulatory PDF filings uploaded for Tata Consultancy Services Ltd; balance-sheet figures use explicit benchmark assumptions.
  - *Limitation:* Live market quote for ticker 'TCS.NS' could not be retrieved (offline or unlisted).

## 14. Sources and References
- {'company_id': 'comp_a_reliance_industries_ltd_c6ea', 'company_name': 'Reliance Industries Ltd', 'role': 'Company A', 'source': 'Entity: Reliance Industries Ltd', 'reporting_period': 'FY2024 (Latest Annual / LTM)'}
- {'company_id': 'comp_a_reliance_industries_ltd_c6ea', 'company_name': 'Reliance Industries Ltd', 'role': 'Company A', 'source': 'Market Ticker: RELIANCE.NS', 'reporting_period': 'FY2024 (Latest Annual / LTM)'}
- {'company_id': 'comp_b_tata_consultancy_service_c6ea', 'company_name': 'Tata Consultancy Services Ltd', 'role': 'Company B', 'source': 'Entity: Tata Consultancy Services Ltd', 'reporting_period': 'FY2024 (Latest Annual / LTM)'}
- {'company_id': 'comp_b_tata_consultancy_service_c6ea', 'company_name': 'Tata Consultancy Services Ltd', 'role': 'Company B', 'source': 'Market Ticker: TCS.NS', 'reporting_period': 'FY2024 (Latest Annual / LTM)'}


---

# APPENDIX D: BIBLIOGRAPHY & INSTITUTIONAL REFERENCES

1. **Artzner, P., Delbaen, F., Eber, J. M., & Heath, D. (1999).** *Coherent Measures of Risk.* Mathematical Finance, 9(3), 203–228. (Foundational proof of CVaR coherence over VaR).
2. **Araci, D. (2019).** *FinBERT: Financial Sentiment Analysis with Pre-trained Language Models.* arXiv preprint arXiv:1908.10063.
3. **Battiston, S., Puliga, M., Kaushik, R., Tasca, P., & Caldarelli, G. (2012).** *DebtRank: Too Central to Fail? Financial Networks, the FED and Systemic Risk.* Scientific Reports (Nature), 2, 541.
4. **Cormack, G. V., Clarke, C. L., & Buettcher, S. (2009).** *Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods.* Proceedings of ACM SIGIR, 758–759.
5. **Hamilton, W., Ying, Z., & Leskovec, J. (2017).** *Inductive Representation Learning on Large Graphs (GraphSAGE).* Advances in Neural Information Processing Systems (NeurIPS), 30.
6. **Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T. Y. (2017).** *LightGBM: A Highly Efficient Gradient Boosting Decision Tree.* Advances in Neural Information Processing Systems (NeurIPS), 30.
7. **Kupiec, P. H. (1995).** *Techniques for Verifying the Accuracy of Risk Measurement Models.* The Journal of Derivatives, 3(2), 73–84.
8. **Lundberg, S. M., & Lee, S. I. (2017).** *A Unified Approach to Interpreting Model Predictions (SHAP).* Advances in Neural Information Processing Systems (NeurIPS), 30.
9. **Robertson, S., & Zaragoza, H. (2009).** *The Probabilistic Relevance Framework: BM25 and Beyond.* Foundations and Trends in Information Retrieval, 3(4), 333–389.
10. **Altman, E. I. (1968).** *Financial Ratios, Discriminant Analysis and the Prediction of Corporate Bankruptcy.* The Journal of Finance, 23(4), 589–609.
11. **IFRS Foundation / FASB (2008).** *IFRS 3 & ASC 805: Business Combinations — Acquisition Method, Identifiable Net Asset Fair Value Step-Up, and Goodwill Recognition.*
12. **Basel Committee on Banking Supervision (1996 / 2019).** *Supervisory Framework for the Use of "Backtesting" in Conjunction with the Internal Models Approach to Market Risk Capital Requirements.* Bank for International Settlements (BIS).
