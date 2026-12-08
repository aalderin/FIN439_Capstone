# Capstone Video 2: Technical Walkthrough

Hi everyone, my name is LiLi Alderink, and this is Video 2 for my FIN 43900 Capstone—the technical walkthrough of the codebase.

Starting with my required disclosures: I used Google Antigravity (Claude and Gemini) to build the integration app and UI, OpenAI Codex for code review, bug fixes, and test verification, and Purdue GenAI Studio inside the app for qualitative committee commentary. All code checks, math, and final decisions are my own. This is an educational demonstration, not investment advice. Let's start with the overall architecture in my FIN439_Capstone repository.

Anyone cloning the repo only needs Python 3.10+ and the two packages in requirements.txt: streamlit and pandas.

The architecture connects three layers without rewriting my earlier work from scratch:

- Reused inputs and engines: dcf.py from Project 1 for NVDA valuation, plus portfolio.py, mandate.py, and prices.csv from Project 2.
- The integration engine: capstone_pipeline.py, written in standard-library Python.
- The AI critic and UI: capstone_ai.py and capstone_app.py.

Without any API key needed, you immediately get our reproducible output—matching capstone_visible_output.md: NVDA DCF at $119.17 vs. $218.06 (-45.35% gap), standalone Project 2 at 65/35 (5.62% volatility), integrated scenario at 45/55 (8.76% volatility), and our decision: HOLD PILOT FOR VALIDATION / DEFER DIRECT NVDA. Now let's walk through how capstone_pipeline.py turns the data into that decision.

First, run_corporate_component dynamically loads dcf.py. It computes NVDA's base-case DCF per share—$119.17—using a 10% WACC and 3% terminal growth, compares it to the $218.06 reference price, and computes the -45.35% valuation gap in decimals (-0.4535). It also calls solve_uniform_growth_shift with the active WACC and terminal growth—returning +17.02% for the base case.

Next is the critical cross-component handoff in translate_corporate_to_vti_return. Notice the unit boundary here: Project 1 stores valuation_gap and WACC as decimals (0.10), while Project 2's portfolio.py stores expected returns and objectives in percentage points (12.30, 6.5). So this function explicitly uses valuation_gap_pct (-45.35), multiplies its magnitude by the assumed 7.5% NVDA weight in VTI to get a 3.40 percentage-point haircut, and subtracts it from VTI's 60-month historical return of 12.30%, giving 8.90%.

Inside run_integrated_pipeline, we call portfolio.lowest_risk_mix twice on the 5-percentage-point long-only grid with our 6.5% return hurdle and 3% reserve minimum:

- Once on the unadjusted CSV sleeves, giving 65% SGOV / 35% VTI at 5.62% volatility.
- Once on the adjusted sleeves (with VTI at 8.90%), forcing the optimizer to shift up to 55% VTI / 45% SGOV just to clear 6.5%, pushing volatility to 8.76%.

Right below that, compute_baselines_and_verdicts compares Equal-Weight and 60/40 against both mixes, and wacc_vs_ai_weight_matrix sweeps WACC from 8% to 12% against AI exposure from 0% to 20%. Next is the Generative AI module in capstone_ai.py.

Deterministic code can calculate weights and volatility, but it can't synthesize cross-component risks into committee critique. So build_committee_prompt and build_committee_qa_prompt package our verified pipeline numbers into a strict evidence-bound prompt and send it to Purdue GenAI Studio (call_purdue_genai using llama3.1:latest)—with a Manual Protocol fallback if someone runs offline without an API key in .env.

To prevent the LLM from inventing numbers or contradicting our math, validate_ai_response applies three deterministic guardrails:

- Numeric grounding (allowed_numbers): A regex scan checks every number in the AI's reply against values actually computed by capstone_pipeline.py. Anything else is flagged.
- Logic and feasibility consistency: If the integrated mix is infeasible (None) and the AI says 'recommend adopting,' or if Project 1 says 'Watch—defer' and the AI says 'buy NVDA directly,' it flags a contradiction.
- Structural completeness: Checks that tension, risks, and a challenge question are all present.

Here in Tab 3 of the live app, I built a red-team test button to prove the guard works. When I inject a fake AI reply recommending immediate adoption with a $260.00 NVDA target and 14.75% return, the guard triggers immediately—flagging $260.00 and 14.75% as unprinted numbers. Let's look at the two highest-risk validation tests.

First is my locked changed-input record committed in f6b1a2c before execution: lowering NVDA terminal growth from 3% to 2%. Because terminal value is 76% of enterprise value, DCF fell from $119.17 to $107.28, VTI adjusted return dropped to 8.49%, and the mix shifted to 40/60 at 9.54% volatility. That test also exposed the reverse-DCF bug we fixed—bringing the corrected 2% growth shift to +20.40%.

Second is our cross-component cliff test—the unverified nvda_weight_in_vti assumption. Looking at the 2D WACC-by-AI-Weight Matrix here in Tab 1: at 10% WACC, the portfolio stays feasible up to 10.0% AI exposure (at 11.12% volatility), and then hits a wall—INFEASIBLE at 12.5% and above. When I click the 25% AI Concentration Cliff preset, adjusted VTI return drops to 0.96%, and the optimizer returns REJECT / NO FEASIBLE MIX. Finally, three clear limitations remain unresolved in the code:

- The valuation-gap haircut (nvda_weight * |gap|) is a hypothetical sensitivity, not an empirical one-year return forecast.
- The inputs have asynchronous dates: a September 10, 2026 NVDA reference price against ETF monthly closes through October 2026.
- Even at the 7.5% baseline assumption, 8.76% modeled volatility breaches our 8% review trigger, and mandate.py's 10% calendar-year loss rule still requires committee clarification.

In Video 3, I'll open with this live app to present the formal recommendation to the Investment Committee.
