# Studio 1 — Interface Audit, End-to-End Test, and Contradiction Probe

> **Current decision, superseding the preliminary pilot language below:** Hold the proposed pilot for validation and defer direct NVDA investment. The 65/35 allocation is the standalone baseline, and 45/55 is an assumption-driven sensitivity scenario, not an implementation recommendation. The scenario's modeled 8.76% volatility exceeds the 8% review trigger; it is not a prediction of actual 65/35 volatility. Do not deploy or scale until the committee reviews the assumptions and trigger.

> **AI Disclosure:** Google Antigravity assisted with structuring the interface audit table, executing the Python test scripts, and proposing the shared interest-rate dependency probe. All independent checks, the pre-run AI-off prediction (`capstone_prework.md`), and claim qualifications are the author's own.  
> **Course Disclaimer:** Educational demonstration for FIN 43900 (Purdue University), not investment advice.

---

## 1. Decision Scope & Connected Components

* **Committee User:** Meridian Foundation Investment Committee.
* **Two-Part Ask:**
  1. **Finance Action:** Maintain a tightly **bounded Pilot** on the Meridian mix (`65% SGOV / 35% VTI` baseline, deferring scaling until forward VTI assumptions reconcile with mega-cap DCF valuations) and **Watch—defer** any direct NVDA initiation.
  2. **System Verdict:** **Revise / Hold for Validation** (qualified for bounded research/monitoring use; not yet approved for unrestricted live rebalancing).
* **Connected Components:**
  * **Corporate Component:** [`Project 1/dcf.py`](Project%201/dcf.py) + [`Skill/investor_panel.py`](Skill/investor_panel.py) (NVDA FCFF DCF valuation and 10-K Legend Panel checks).
  * **Investment Component:** [`portfolio.py`](portfolio.py) + [`mandate.py`](mandate.py) (Meridian ETF grid optimizer and IPS reserve/issuer limits).
  * **Integration Bridge:** [`capstone_pipeline.py`](capstone_pipeline.py) (`run_corporate_component` $\rightarrow$ `translate_corporate_to_vti_return` $\rightarrow$ `lowest_risk_mix`).

---

## 2. Interface Audit Register

Checking every handoff contract between Project 1 (NVDA) and Project 2 (Meridian Portfolio):

| Interface | Expected contract | Actual | Failure consequence | Repair / qualification |
| :--- | :--- | :--- | :--- | :--- |
| **Entity / Ticker** | Issuer evaluated in P1 matches an explicit equity sleeve or index driver in P2 | P1 evaluates single issuer `NVDA`; P2 optimizes 4-ETF universe (`SGOV`, `VGIT`, `VCIT`, `VTI`) where `NVDA` sits inside `VTI` | Misattribution: treating single-stock DCF drag as an isolated idiosyncratic risk ignores broader mega-cap AI correlation inside `VTI` | Label `nvda_weight_in_vti` explicitly as an assumed correlated-exposure parameter (`7.5%` baseline; `25%` stress test) rather than a verified holdings feed |
| **Date / As-Of** | Common observation cutoff across corporate filings, stock price, and ETF returns | P1 uses NVDA FY2026 10-K (`2026-01-25`) and Sept 2026 price (`$218.06`); P2 uses `prices.csv` (`2021-11` to `2026-10`, downloaded `2026-10-22`) | Stale corporate price (`$218.06`) against newer October ETF prices could under- or overstate the true valuation drag | Disclose asynchronous as-of dates in the memo and require synchronized price refresh before any real capital deployment |
| **Currency / Scale** | Identical dollar scaling across components | P1 DCF inputs are in **USD millions** (`96,896.0`) and output is **USD/share** (`$119.17`); P2 returns are dimensionless **% per year** | No direct crash, because the bridge passes a dimensionless ratio (`valuation_gap`) rather than raw dollars | Enforce explicit `_usd` and `_pct` suffixes on dictionary keys in `capstone_pipeline.py` |
| **Units / Sign** | Both modules use matching decimal or percentage-point conventions | P1 stores `WACC = 0.10` and `valuation_gap = -0.4535` (decimals); P2 stores `expected_return = 12.30` and `OBJECTIVE_RETURN = 6.5` (percentage points) | Passing `-0.4535` without `× 100` would shrink the `-3.40 pt` haircut to `-0.034 pts`, silently erasing the corporate warning | Explicitly convert `valuation_gap_pct = valuation_gap * 100.0` inside `capstone_pipeline.py` and keep `abs(gap_pct)` subtraction explicit |
| **Frequency / Annualization** | Consistent annual horizon | P1 uses annual 5-year explicit FCFF projections discounted at annual WACC (`10.0%`); P2 annualizes monthly ETF returns (`mean * 12`, `std * sqrt(12)`) | Arithmetic annualization (`mean * 12`) vs geometric DCF compounding creates minor horizon mismatch | Qualify P2 estimates as historical arithmetic annual averages, not geometric forward DCF yields |
| **Price Basis** | Consistent total-return vs price-only basis | P1 `TARGET_SHARE_PRICE` (`$218.06`) is spot share price; P2 `prices.csv` uses Yahoo Finance **Adjusted Close** (includes dividends) | Comparing spot price gap to total-return ETF drift ignores VTI's ~1.3% dividend yield cushion | Document dividend omission as a conservative bias in the P1-to-P2 haircut |
| **Scenario / Shared Rate Regime** | Discount rate and cash yield respond consistently to Treasury yields | P1 holds `WACC = 10.00%` fixed; P2 holds `SGOV = 3.83%` fixed from historical sample | Independent rate shocks miss the joint link: Fed cuts reduce `SGOV` cash yield while lowering `WACC` (see Probe in Section 4) | Added joint rate-regime check (`WACC = 9%` + `SGOV = 2.5%`) and paired reversal triggers |
| **Portfolio Weight & IPS Limit** | Direct issuer cap vs indirect ETF exposure | `mandate.py` enforces `ISSUER_LIMIT = 8.0%` on single companies while exempting `diversified fund` (`VTI`) | At `55%` VTI and `7.5%` NVDA weight, indirect NVDA exposure is `4.13%` (compliant); at `25%` correlated AI weight, effective AI exposure reaches `13.75%+` | Keep `VTI` exempt per IPS text, but monitor correlated mega-cap exposure separately |

---

## 3. End-to-End Changed-Input Test (`7.5%` $\rightarrow$ `25.0%` Correlated Weight)

* **Pre-Run AI-Off Prediction (Locked in `capstone_prework.md` at `1:08 AM, 12/1/2026`):**  
  Changed `nvda_weight_in_vti` from `7.5%` to `25.0%`. Predicted that adjusted VTI expected return drops below the `6.5%` mandate hurdle so **no portfolio on the grid (even 100% VTI) can reach 6.5%**, making the committee action **infeasible**.

* **Command Executed:**  
  `.\.venv\Scripts\python.exe -c "import capstone_pipeline; r=capstone_pipeline.run_integrated_pipeline(nvda_weight_in_vti=0.25); ..."`

* **Before / After Results:**

| Metric | Baseline Integrated (`7.5%` NVDA weight) | Changed Run (`25.0%` Correlated AI Weight) | Reconciliation |
| :--- | :---: | :---: | :--- |
| **NVDA Valuation Gap (P1)** | `-45.35%` (`$119.17` vs `$218.06`) | `-45.35%` (unchanged) | Held fixed |
| **VTI Historical Return (60m)** | `12.30%` | `12.30%` (unchanged) | Held fixed |
| **Corporate Haircut Applied** | `-3.40 pts` | **`-11.34 pts`** | Scaled linearly with weight |
| **Adjusted VTI Return** | `8.90%` | **`0.96%`** | **Matches prediction** (`< 6.5%`) |
| **Optimal Allocation** | `45% SGOV / 55% VTI` (`8.76%` vol) | **`None` (No qualifying mix)** | **Matches prediction** (grid infeasible) |
| **Action recorded at Studio 1 (superseded for baseline; see current decision above)** | `BOUNDED PILOT / DEFER SCALING` | **`REJECT / NO FEASIBLE MIX`** | Infeasibility matches prediction |

* **Conclusion:** The human-authored AI-off prediction matched the empirical execution completely. If NVDA's `-45.35%` DCF overvaluation applies across `25%` of VTI's AI-exposed mega-cap weight rather than `7.5%` alone, the `6.5%` return mandate becomes mathematically unachievable on the current 4-ETF grid.

---

## 4. AI Contradiction / Shared-Dependency Probe & Verification

* **AI Probe Identified:**  
  Project 1 (`dcf.py`) and Project 2 (`portfolio.py`) appear independent at the rate layer, but **both share an implicit dependence on risk-free Treasury yields**:
  * Project 2's baseline (`65% SGOV / 35% VTI`) relies heavily on `SGOV` yielding `3.83%` to minimize volatility.
  * Project 1's DCF anchors NVDA's `WACC` at `10.00%`.
  * If rates fall (a monetary easing cycle), **SGOV's yield drops** (hurting Project 2's safe floor) while **NVDA's WACC falls** (lifting DCF fair value and shrinking the valuation penalty on VTI). Holding one constant while shocking the other gives a distorted risk picture.

* **Independent Verification (Executed in Python):**
  1. **Lower WACC only (`WACC = 9.0%`, `SGOV = 3.83%`):** NVDA base DCF rises from `$119.17` to **`$139.68`** (`-35.94%` gap), lifting adjusted VTI return to **`9.60%`**, improving the mix to **`50% SGOV / 50% VTI`** (`7.97%` vol).
  2. **Lower SGOV only (`WACC = 10.0%`, `SGOV = 2.50%`, `VTI = 8.90%`):** Forces equity up to **`65% VTI / 35% SGOV`** (`10.33%` vol).
  3. **Simultaneous rate-cut scenario (`WACC = 9.0%` AND `SGOV = 2.50%`):** Yields **`40% SGOV / 60% VTI`** (`6.76%` expected return, **`9.54%`** volatility)—still elevated above Project 2's standalone `5.62%` volatility, confirming that falling cash yields hurt the portfolio more than a 100 bps WACC reduction helps it.

---

## 5. Claim Qualification & Reversal Trigger

* **Qualified Claim (`C5` in `evidence_graph.csv`):**  
  Qualify the `8.90%` integrated VTI return (`45% SGOV / 55% VTI`) as a **single-issuer (`7.5%`) sensitivity floor**, not a full-market correlation guarantee. Because correlated mega-cap AI exposure (`25%` weight) renders the `6.5%` mandate infeasible (`0.96%` VTI return), the committee must **not** scale the Meridian pilot beyond bounded test capital without independent forward-return estimates for non-AI equities and fixed income.
* **Updated Reversal Triggers:**
  * Freeze / reject allocation if correlated AI-exposed equity weight > `12%` under a `>40%` DCF overvaluation gap, OR if portfolio volatility exceeds `8.0%`, OR if `SGOV` yield drops below `2.50%`.
