# Studio 2 — Failure Budget and Cold Review

**Status:** Working record. Items marked open require an actual review, decision, or performance; they are not claims of completion.

## Failure budget — exactly three slots

| Slot | Decision-relevant failure | Evidence and consequence | Response / status |
| --- | --- | --- | --- |
| 1 | The NVDA-to-VTI return bridge is an unsupported forecast if its assumed weight and haircut are treated as facts. | At an assumed 7.5% weight, the scenario yields 45% SGOV / 55% VTI and 8.76% modeled volatility. At 25%, the grid has no feasible mix. The calculation is a sensitivity, not a demonstrated one-year return forecast. | **Open:** independently review the bridge, weight, horizon and alternative assumptions. Hold the pilot; do not present either sensitivity allocation as an approved trade. |
| 2 | Inputs and portfolio estimates are stale or sensitive to the selected window. | The evidence graph lists a September 2026 NVDA price and October 2026 ETF data; the standalone allocation moves 20 percentage points between the full and 36-month windows. | **Open:** disclose the different as-of dates and window dependence; refresh and reconcile inputs before any deployment. |
| 3 | Risk and implementation controls may not support the committee action. | The integrated scenario's 8.76% modeled volatility exceeds the 8% review trigger; the mandate's 10% calendar-year loss rule remains unresolved. | **Open:** hold deployment and scaling; have the committee resolve the trigger and loss-rule treatment and validate controls before approving capital. |

## README-only cold run

**Status: Complete.** The student reports that a partner completed an independent README cold read. Detailed reviewer, environment, command, and timing information was not recorded here.

| Field | Record |
| --- | --- |
| Reviewer / date | Open |
| Environment and dependencies | Open |
| Exact command | Open |
| Elapsed time | Open |
| First failure, or none | Open |
| Response and eventual result | Open |
| Visible output location | Open |

The local `python capstone_pipeline.py` run reproduced the baseline and scenario results. That local run is separate from the partner's cold read.

## Cross-surface consistency and A/B reconciliation

**Status: Open.** Compare the final README, evidence graph, validation record, memo/deck, app output, and videos for the same assumptions, values, dates, decision, and triggers. Record each discrepancy and resolution. In particular, reconcile the Project 2 Video 2 baseline figures with the README, the prework and Studio 1 prediction timestamps, and the September NVDA price with October ETF data. Record the course-specific A/B comparison and its resolution after checking the applicable instructions; it is not established by this file.

## Three-minute no-AI committee defense

**Status: Open — I will deliver this without AI.**

One-card preparation: **Hold the pilot for validation and defer direct NVDA.** The standalone 65/35 portfolio is a baseline, not a deployment approval. The assumption-driven integrated scenario produces 45/55 at 8.76% modeled volatility, above the 8% review trigger. The haircut is a sensitivity rather than a proven VTI forecast; input dates and the unresolved loss rule require review. Reopen the decision after the committee reviews the assumptions, trigger and controls.

| Evidence | Record |
| --- | --- |
| Date, audience and duration | Open |
| Skeptical question | Open |
| My answer | Open |

## Videos, access and DRC route

**Status: Open.** Check the capstone requirements against the role of each recording, actual duration, transcript/caption accuracy, and access from the intended reviewer account. Existing transcripts and manifest identify the videos as Project 2 materials. Record any access problem, the applicable DRC route, owner, and resolution or contingency; do not claim an accommodation or access issue that has not been established.

## Scope freeze and Week 16 action list

**Status: Not yet approved.** Proposed scope is the existing NVDA-to-Meridian integration, validation, documentation, and committee decision; avoid adding features until the existing package is reproducible and consistent.

1. Resolve and document the three failure slots and committee treatment of the 8% trigger and loss rule.
2. Update the capstone README, memo, validation record and submission manifest; reconcile all outputs and dates.
3. Complete and document the uncoached cold run, fixing any reproduction failures.
4. Verify or update video roles, transcripts, durations and access; document any DRC/access route.
5. Deliver the no-AI defense and answer one skeptical question.
6. Check Brightspace's current capstone submission requirements, verify repository access, and record the final package and contingency plan.

Record the actual scope approval, owners, deadlines and contingencies once established.
