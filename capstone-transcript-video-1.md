# Capstone Video 1: Build and AI Check

Hi everyone, my name is LiLi Alderink, and this is Video 1 for my FIN 43900 Capstone.

To open with my required statements: I used Google Antigravity with Claude and Gemini to help build the integration code and Streamlit app, OpenAI Codex to review the files, fix bugs, and reconcile the docs, and Purdue GenAI Studio inside the app itself for risk commentary. All of the checks, math verification, and final decisions are my own. This is for educational demonstration only, not investment advice. For the capstone, I didn't start from scratch—I connected my Project 1 NVIDIA DCF model with my Project 2 Meridian portfolio optimizer.

By itself, my Project 2 portfolio looked really calm: 65% SGOV and 35% VTI, with a 6.79% expected return and just 5.62% modeled volatility.

But when I connected Project 1, a real tension popped up. Project 1 values NVIDIA at $119.17 against a $218.06 reference price—a -45.35% valuation gap, with a 'Watch—defer' stance. To see if that corporate warning actually changes the portfolio decision, I built a bridge in capstone_pipeline.py that applies that gap to an assumed 7.5% NVDA weight in VTI. That creates a 3.40 percentage-point haircut, lowering VTI's return input from 12.30% down to 8.90%.

Once VTI drops to 8.90%, hitting our 6.5% mandate hurdle forces the optimizer to shift from 65/35 to 45% SGOV and 55% VTI, pushing modeled volatility up to 8.76%. That crosses our 8% review trigger.

So connecting the two models is why my conclusion shifted from just piloting a 65/35 mix to: hold the pilot for validation, defer direct NVDA, and mark the system 'revise / hold for validation' until the dates, assumptions, and unresolved 10% calendar-year loss rule are reviewed. I also ran locked sensitivity tests to see what actually drives that decision.

First, I committed a prediction in commit f6b1a2c before running it, lowering NVDA's terminal growth from 3% to 2%. As I predicted, the DCF dropped from $119.17 to $107.28, VTI's adjusted return fell to 8.49%, and the mix shifted to 40/60 at 9.54% volatility—meaning the decision still held as 'hold pilot for validation.'

What surprised me more is what happened when I checked the assumed weight in VTI instead: raising that correlated AI weight from 7.5% to 12.5% or 25% causes adjusted VTI return to collapse—to 0.96% at 25%—leaving no feasible portfolio on the grid at all. So the unverified weight assumption drives the cliff far more than the DCF terminal growth.

Finally, here are two concrete places where I checked and challenged AI output rather than just trusting it:

First, while reading the integration code before my terminal-growth test, I noticed a bug in how the reverse-DCF solver was wired: run_corporate_component wasn't passing the updated WACC and terminal growth overrides into solve_uniform_growth_shift. So when terminal growth changed to 2%, the reverse-DCF shift stayed stuck at +17.02%. After confirming that defect in the locked test, we fixed the solver call so 2% terminal growth correctly reports +20.40 percentage points, and substituting it back matches $218.06.

Second, here in docs/validation-and-ai-use.md is the live response from Purdue GenAI Studio (llama3.1:latest) inside my app. Notice that my code's guardrail marked it PASS—it had zero invented numbers and had all three sections.

But when we actually read and challenged the text, it only mentioned the -45.35% valuation gap. It completely skipped the 7.5% weight assumption, the 3.40-point haircut, and the fact that 8.76% volatility breaches the 8% trigger. That proved to me that a numeric guard alone doesn't prove an AI summary is decision-ready—a human still has to audit the economic logic. Plus, when testing that live API call in Streamlit, raw dollar signs triggered LaTeX math formatting, so I had to catch and fix that rendering bug too. So overall, integrating the two projects revealed real cross-component tension, our locked tests held, and auditing both the code and the live GenAI critic kept the numbers honest. In Video 2, I'll walk through the technical architecture and code.
