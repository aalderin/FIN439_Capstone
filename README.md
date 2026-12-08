# Integrated Capstone — Corporate Valuation & Meridian Portfolio Decision System

**AI disclosure:** I used Google Antigravity (Claude and Gemini models) for integration architecture, UI development, and documentation, and OpenAI Codex for code review, lock-test corrections, and validation documentation. The system also integrates Purdue GenAI Studio for qualitative committee risk commentary with deterministic output guards. The analysis, data verification, and final judgment are mine. **Education only; not investment advice.**

---

## 1. Two-Part Committee Recommendation

* **Finance / Investment Action:** **HOLD PILOT FOR VALIDATION / DEFER DIRECT NVDA**  
  Maintain only bounded research status on the Meridian portfolio (`65% SGOV / 35% VTI` standalone baseline at `6.79%` return and `5.62%` modeled volatility) and defer direct NVDA initiation (`$119.17` base-case DCF value vs. `$218.06` reference price, `-45.35%` valuation gap). Under the integrated assumption-driven sensitivity (`7.5%` assumed NVDA weight in VTI $\rightarrow$ `8.90%` adjusted VTI return), the optimizer shifts to `45% SGOV / 55% VTI` (`6.62%` return, `8.76%` modeled volatility), breaching the portfolio's `8.0%` volatility review trigger.
* **System Governance Verdict:** **REVISE / HOLD FOR VALIDATION**  
  The committee should not deploy or scale capital until it synchronizes asynchronous as-of dates, verifies correlated AI/mega-cap equity weights, resolves the `8.0%` volatility trigger and the IPS `10%` calendar-year loss rule, and completes an independent cold run.

---

## 2. Cold-Run Setup & Launch

From a clean copy of [`FIN439_Capstone`](https://github.com/aalderin/FIN439_Capstone) with Python 3.10 or newer:

```powershell
# 1. Clone the canonical Capstone repository
git clone https://github.com/aalderin/FIN439_Capstone.git
cd FIN439_Capstone

# 2. Create a virtual environment and install dependencies
python -m venv .venv

# Windows PowerShell:
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
# macOS / Linux:
# source .venv/bin/activate && python -m pip install -r requirements.txt
```

### Run the Deterministic CLI Pipeline (Standard Library Only)

```powershell
.\.venv\Scripts\python.exe capstone_pipeline.py
```

This prints the Project 1 NVDA DCF valuation (`$119.17` vs. `$218.06`), the return bridge (`12.30% -> 8.90%`), the standalone (`65/35`, `5.62%` vol) and integrated sensitivity (`45/55`, `8.76%` vol) mixes, and the committee decision.

### Run the Interactive Web Terminal

```powershell
.\.venv\Scripts\python.exe -m streamlit run capstone_app.py
```

Open the local URL shown in the terminal (typically `http://localhost:8501`). The web terminal provides:
1. **1-Click Scenario Presets:** Baseline (`60m · 7.5% AI`), 36-Month Recency Trap, Fed Rate-Cut Regime (`9% WACC · 2.5% SGOV`), and AI Concentration Cliff (`25% VTI`).
2. **Committee Dashboard:** Side-by-side allocation table and bar chart, Mandate & Baselines table (Equal-Weight, 60/40 Benchmark, Standalone, Integrated), Correlated AI Concentration Stress Curve (`0% -> 25%`), and a color-coded **2D `WACC × AI Weight` Stress Matrix**.
3. **Corporate DCF & Interface Bridge:** Step-by-step unit conversion (`valuation_gap_decimal -> percentage points`) and sleeve assumption comparison.
4. **Load-Bearing GenAI Critic & Guardrails (`capstone_ai.py`):** Calls Purdue GenAI Studio (`llama3.1:latest`)—or works offline via the built-in **Manual Protocol**—to produce a Committee Risk Brief and answer skeptical committee Q&A, audited by a deterministic numeric-grounding, feasibility-consistency, and structural guard, plus a one-click Red-Team Guardrail test button. (Optional API setup is documented in [`.env.example`](.env.example); never commit a real API key.)
5. **Evidence Graph & Export:** Interactive [`evidence_graph.csv`](evidence_graph.csv) viewer and JSON/CSV download buttons.

---

## 3. Reused Modules & Generative-AI Pointer

* **Reused from Project 1 (Corporate Finance):** [`Project 1/dcf.py`](Project%201/dcf.py) / [`dcf.py`](dcf.py) — 5-year NVDA FCFF DCF (`STARTING_FCFF = 96,896.0` USD millions, `WACC = 10.0%`, `TERMINAL_GROWTH = 3.0%`, `DILUTED_SHARES = 24,514.0`M) and Reverse-DCF growth solver (`+17.02%` shift at `$218.06`).
* **Reused from Project 2 (Investment Management):** [`portfolio.py`](portfolio.py), [`mandate.py`](mandate.py), [`prices.csv`](prices.csv) — 60-month ETF price history (`SGOV`, `VGIT`, `VCIT`, `VTI`), covariance estimation, 5-percentage-point long-only optimizer, and IPS constraints (`>= 6.5%` return, `>= 3.0%` reserve-eligible, `8.0%` single-issuer cap).
* **Cross-Component Integration (`capstone_pipeline.py`):** `run_corporate_component` $\rightarrow$ `translate_corporate_to_vti_return` $\rightarrow$ `run_integrated_pipeline`, plus `compute_baselines_and_verdicts`, `ai_weight_sensitivity_sweep`, and `wacc_vs_ai_weight_matrix`.
* **Load-Bearing Generative AI Component (`capstone_ai.py`):**
  * `build_committee_prompt(result)` & `build_committee_qa_prompt(result, question)` — assemble evidence-bound prompts strictly from computed pipeline values.
  * `call_purdue_genai(...)` — invokes Purdue GenAI Studio (`https://genai.rcac.purdue.edu/api/chat/completions`).
  * `validate_ai_response(...)` — checks numeric grounding against `allowed_numbers(result)`, flags feasibility/stance contradictions, and verifies required sections. Validation evidence is recorded in [`docs/validation-and-ai-use.md`](docs/validation-and-ai-use.md).

---

## 4. Data Sources, As-Of Dates & Known Limitations

* **NVDA Valuation Inputs:** FY2026 Form 10-K (period ending January 25, 2026) and reference market price `$218.06` recorded September 10, 2026.
* **ETF Price Series:** [`prices.csv`](prices.csv) contains 60 monthly Yahoo Finance Adjusted Close prices for `SGOV`, `VGIT`, `VCIT`, and `VTI` (November 2021 – October 2026, downloaded October 22, 2026).
* **Known Limitations:**
  1. *Simplified Return Bridge:* Applying a stock DCF valuation gap scaled by an assumed `7.5%` weight (`-3.40 pts`) is an illustrative sensitivity test, not an empirical one-year return forecast.
  2. *Asynchronous Dates:* The September 2026 NVDA spot price and October 2026 ETF price history are not aligned to a single valuation cutoff.
  3. *Window Sensitivity & Cliff:* Standalone Project 2 weights swing by `20` percentage points between the 60-month and 36-month samples; integrated feasibility collapses (`INFEASIBLE`) at `12.5%+` assumed AI/NVDA weight (`10.0%` WACC).
  4. *Unresolved IPS Rule:* The `10%` calendar-year max loss rule in `mandate.py` requires CIO clarification before capital deployment.

---

## 5. Repository Map

```text
FIN439_Capstone/
├── README.md                        # Capstone reproduction guide & overview (this file)
├── requirements.txt                 # Minimal app dependencies (streamlit, pandas)
├── .env.example                     # Empty Purdue GenAI Studio env template (no secrets)
├── capstone_pipeline.py             # Integrated P1 -> P2 calculation & stress-matrix engine
├── capstone_ai.py                   # Purdue GenAI Studio critic, Q&A prompt, & output guard
├── capstone_app.py                  # Streamlit interactive committee desk
├── capstone_visible_output.md       # Frozen visible output snapshot for cold reviewers
├── dcf.py / Project 1/dcf.py        # Reused Project 1 NVDA FCFF DCF & reverse-DCF module
├── portfolio.py                     # Reused Project 2 covariance & grid optimizer
├── mandate.py                       # Reused Project 2 Meridian IPS compliance rules
├── prices.csv                       # 60-month adjusted closes (SGOV, VGIT, VCIT, VTI)
├── evidence_graph.csv               # Claim-to-test traceability ledger (C1-C6)
├── studio_1_interface_audit.md      # Studio 1 interface register, 25% test, & rate probe
├── studio_2_cold_review.md          # Studio 2 failure budget & cold-run log
├── terminal_growth_prediction.md    # Pre-committed AI-off prediction (commit f6b1a2c)
├── terminal_growth_test_result.md   # Observed 2% terminal growth result & solver fix
├── capstone-submission-manifest.md  # 14-row Capstone manifest & status checklist
└── docs/
    ├── decision-memo.md             # Formal Capstone Investment Committee memo
    ├── validation-and-ai-use.md     # Locked records, GenAI response/challenge, & audits
    └── launch-post.md               # Substack-style Capstone story (~780 words)
```

---

## 6. Presentation Video Directory

See the [`capstone-submission-manifest.md`](capstone-submission-manifest.md) for submission details and transcript links.

* **Video 1 — System Build & AI Checks ($\le$ 6:00):** https://youtu.be/Hz1KgeFmuAw — [transcript](docs/transcript-video-1.txt)
* **Video 2 — Technical Code & Guardrail Walkthrough ($\le$ 10:00):** https://youtu.be/PJdvZLV4p-o — [transcript](docs/transcript-video-2.txt)
* **Video 3 — Live App & Committee Defense ($\le$ 8:00):** https://youtu.be/VfpvrI7SPdE — [transcript](docs/transcript-video-3.txt)
