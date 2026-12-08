# Capstone decision memo — Meridian Foundation

**AI disclosure:** Google Antigravity and OpenAI Codex assisted with development, review, and drafting. I am responsible for reviewing the analysis and decision. **Education only; not investment advice.**

**Decision:** Hold the proposed pilot for validation and defer direct NVDA investment. **System verdict:** Revise / hold for validation. The committee should not deploy or scale until it reviews the sensitivity assumptions, the 8% risk trigger, the unresolved calendar-year loss rule, and implementation controls.

The standalone historical model produces 65% SGOV / 35% VTI, a 6.79% expected return and 5.62% modeled annual volatility. This is the Project 2 baseline, not an approved trade. Project 1 values NVDA at $119.17 against a $218.06 reference price, a −45.35% gap. The integration applies that gap to an assumed 7.5% NVDA weight in VTI, reducing the historical VTI return input from 12.30% to 8.90%. Under that assumption the optimizer produces 45% SGOV / 55% VTI, 6.62% expected return and 8.76% modeled volatility. That scenario exceeds the 8% review trigger; its allocation is not an implementation recommendation.

The haircut is a hypothetical sensitivity, not an established conversion of a valuation gap into an annual ETF return or a forecast of actual 65/35 volatility. A 25% assumed correlated exposure makes the grid infeasible. The NVDA reference price and ETF history have different as-of dates, and the Project 2 allocation is sensitive to its estimation window. These limitations support holding the decision until assumptions and current inputs are independently reviewed. The evidence and prior tests are in [evidence_graph.csv](../evidence_graph.csv) and [Studio 1 audit](../studio_1_interface_audit.md).

**Reopen the decision:** reconcile dates and forward-return assumptions, review the 8% trigger and unresolved 10% calendar-year loss rule with the committee, and validate the controls and reproducibility. This is an educational analysis, not investment advice.

**AI use:** Google Antigravity assisted earlier development and documentation as described in the project records. OpenAI Codex assisted in organizing this capstone memo and reconciling the decision language; I am responsible for reviewing and owning the final judgment.
