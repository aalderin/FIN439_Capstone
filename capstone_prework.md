# Week 15 Prework — Integrated Capstone Skeleton

> **Current decision, superseding the preliminary recommendation below:** Hold the proposed pilot for validation and defer direct NVDA investment. The 65/35 allocation is the standalone baseline; the 45/55 allocation is an assumption-driven sensitivity scenario, not an implementation recommendation. Its modeled 8.76% volatility exceeds the 8% review trigger. This does not predict the actual volatility of the 65/35 portfolio. Do not deploy or scale until the assumptions and trigger are reviewed.

> **AI Disclosure:** Google Antigravity (Gemini/Claude) helped assemble the integration skeleton (`capstone_pipeline.py`, `capstone_app.py`) and locate existing Project 1 and Project 2 files. All financial judgments, validations, and the AI-off prediction below are my own.  
> **Course Disclaimer:** Educational demonstration for FIN 43900 (Purdue University), not investment advice.

---

## 1. Component Inventory (Located Reused Artifacts)

| Project | Role in Capstone | Component File(s) | Existing README / Memo / Validation Evidence |
| :--- | :--- | :--- | :--- |
| **Project 1 (Corporate Finance — NVDA)** | Issuer valuation, WACC/reverse-DCF check, and operating cash conversion screen | [`Project 1/dcf.py`](Project%201/dcf.py)<br>[`Project 1/nvda_proforma.py`](Project%201/nvda_proforma.py)<br>[`Skill/investor_panel.py`](Skill/investor_panel.py) | [`Project 1/README.md`](Project%201/README.md)<br>[`Project 1/NVDA_2026-09-03_report.md`](Project%201/NVDA_2026-09-03_report.md)<br>[`Project 1/Locked_Changed_Input_Record.md`](Project%201/Locked_Changed_Input_Record.md)<br>[`lab-19.md`](lab-19.md) |
| **Project 2 (Investment Management — Meridian)** | Mandate compliance, lowest-volatility ETF grid optimizer, and point-in-time macro signal | [`portfolio.py`](portfolio.py)<br>[`app.py`](app.py)<br>[`mandate.py`](mandate.py)<br>[`asof_app.py`](asof_app.py)<br>[`prices.csv`](prices.csv) | [`README.md`](README.md)<br>[`decision-memo.md`](decision-memo.md)<br>[`validation-and-ai-use.md`](validation-and-ai-use.md)<br>[`lab-17-point-in-time.md`](lab-17-point-in-time.md)<br>[`lab-20.md`](lab-20.md) |
| **Capstone Integration Skeleton** | Passes Project 1 NVDA DCF valuation gap into Project 2 VTI return assumption & compares allocations | [`capstone_pipeline.py`](capstone_pipeline.py)<br>[`capstone_app.py`](capstone_app.py)<br>[`evidence_graph.csv`](evidence_graph.csv) | To be expanded in Week 15 Studios 1 & 2 |

---

## 2. Preliminary Two-Part Committee Decision

1. **Finance / Investment Action:** **Maintain a tightly bounded Pilot (defer scaling)** on the Meridian multi-asset allocation (`65% SGOV / 35% VTI`, 6.79% return, 5.62% volatility) and **Watch—defer** any direct NVDA initiation.
   * *Why the components create tension:* Standalone Project 2 relies on VTI continuing to earn its 60-month historical return of **12.30%** (or 22.00% over 36 months). However, Project 1 values VTI's largest constituent (NVDA) at **$119.17/share** versus a **$218.06** market price (**-45.35% valuation gap**, requiring 47% $\rightarrow$ 27% FCFF growth at 10% WACC), and Lab 19 flags a Burry cash-conversion failure on NVDA. When that corporate valuation drag is passed into Project 2 (`-3.40 pts` haircut on VTI $\rightarrow$ `8.90%`), clearing the 6.50% return hurdle forces equity exposure up to **55% VTI / 45% SGOV** and pushes portfolio volatility from **5.62%** up to **8.76%**.
2. **System Governance Verdict:** **Revise / Hold for Validation** — do not approve for unrestricted institutional allocation until the corporate-to-portfolio return-haircut interface, lookback fragility, unresolved 10% calendar-year loss rule, and live GenAI risk-brief guardrails pass Week 15–16 validation.

---

## 3. Named Components & Material Input Exchanged

* **Corporate / Issuer Component:** [`Project 1/dcf.py`](Project%201/dcf.py) (`run_corporate_component` in `capstone_pipeline.py`) — evaluates NVIDIA (NVDA) intrinsic value per diluted share, WACC, and valuation gap.
* **Investment Component:** [`portfolio.py`](portfolio.py) & [`mandate.py`](mandate.py) (`lowest_risk_mix` + Meridian IPS rules) — optimizes SGOV, VGIT, VCIT, and VTI weights subject to the $\ge 6.5\%$ expected-return objective, $\ge 3.0\%$ reserve minimum, and $8.0\%$ single-issuer limit.
* **Material Input Exchanged (Corporate $\rightarrow$ Investment):**
  1. `valuation_gap_decimal` (`-0.4535`, i.e., `-45.35%` overvaluation of NVDA at `$218.06` vs. `$119.17` DCF value) and `wacc_decimal` (`0.10`).
  2. `corporate_stance` (`"Watch—defer"`).
  3. **Handoff Rule (`translate_corporate_to_vti_return`):** Converts Project 1's decimal valuation gap into percentage-point units via `haircut_pct = nvda_weight_in_vti * abs(valuation_gap_pct)` (`7.5% * 45.35% = 3.40 pts`), reducing VTI's expected return input to `portfolio.py` from `12.30%` to `8.90%`.

---

## 4. Integration Smoke Test Output (Executed Skeleton)

Command: `.venv\Scripts\python.exe capstone_pipeline.py` (or `streamlit run capstone_app.py`)

* `[Corporate P1]` NVDA DCF: `$119.17` vs Price: `$218.06` (`-45.35%` gap, `10.00%` WACC, `Watch—defer`)
* `[Interface]` Unadjusted VTI Return (`12.30%`) $\rightarrow$ `-3.40 pts` valuation haircut $\rightarrow$ Adjusted VTI Return (`8.90%`)
* `[Standalone P2]` `65% SGOV / 35% VTI` | Return: `6.79%` | Volatility: `5.62%` | Reserve: `65.0%`
* `[Integrated]` `45% SGOV / 55% VTI` | Return: `6.62%` | Volatility: `8.76%` | Reserve: `45.0%`

---

## 5. Final 30 Minutes — YOUR AI-Off Interface Prediction

> **Instructions (Per Handout):** Complete this section **with AI closed** during your final 30 minutes of Prework, before Tuesday's Studio 1. Pick **one** interface boundary (`entity`, `date/as-of`, `currency`, `unit`, `frequency`, `price basis`, `scenario`, `weight`, or `version`) between Project 1 and Project 2 that could fail silently or break the decision.

* **Date / Time Completed (AI Closed):** `1:11AM, 12/1/2026`
* **Interface Boundary Selected:** `NVDA Weight in VTI`
* **What could fail at this interface (in your own words):**  
  `VTI doesn't have just NVDA, it has Microsoft, Apple, Amazon, Meta, Alphabet, and Broadcom. They all depend on the same AI capex cycle priced into NVDA's DCF. If NVDA's -45.35% overvaluation really reflects 25-30% of VTI's AI-exposed mega-cap weight instead of just 7.5%, VTI's adjusted return drops so low that the optimizer breaks, meaning that there is no portfolio on the grid that can reach 6.5% anymore.`
* **AI-Off Prediction (If this input/interface is perturbed or fails):**  
  * **Input / Condition Changed:** `Assumed NVDA/AI-exposed weight in VTI changed from 7.5% -> 25%`
  * **Predicted Output Direction:** `Adjusted VTI expected return drops below the 6.5% mandate hurdle, so no portfolio on the grid (even 100% VTI) can reach 6.5%.`
  * **Predicted Effect on Committee Action:** `Become infeasible`
