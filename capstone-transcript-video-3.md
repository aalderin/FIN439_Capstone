# Capstone Video 3: Investment Committee Presentation

Good morning, members of the Investment Committee. My name is LiLi Alderink, and this is my FIN 43900 Capstone committee presentation.

Before I begin, my disclosures: I used Google Antigravity, with Claude and Gemini, to help build the integration app and interface; OpenAI Codex for code review, corrections, and validation support; and Purdue GenAI Studio for qualitative committee commentary. I reviewed the analysis and take responsibility for the final recommendation. This is an educational demonstration, not investment advice.

My recommendation is to hold the proposed portfolio pilot for validation and defer a direct investment in NVIDIA.

The standalone portfolio looks promising, but when I connect it to my NVIDIA valuation, the resulting sensitivity scenario raises enough questions that I would not deploy or scale the pilot yet.

Here is the decision the committee is considering.

In Project 2, the standalone portfolio model selected 65% SGOV and 35% VTI. Based on the historical inputs, that mix has a modeled annual return of 6.79% and volatility of 5.62%. It clears the foundation's 6.5% return hurdle while holding more than the required 3% reserve minimum.

That is our starting point, but it is not an approved trade. The model relies on historical returns, and the allocation is sensitive to the period we use to estimate them.

Project 1 adds another concern. My discounted cash flow model values NVIDIA at $119.17 per share, compared with the project's $218.06 reference price. That is a valuation gap of approximately negative 45.35%.

That gap does not tell us NVIDIA's stock price will fall by 45%. It tells us that, under my DCF assumptions, the reference price is well above my estimate of value. Given that gap and the model's sensitivity to its assumptions, I recommend deferring a direct NVIDIA investment.

The capstone connects those two projects by asking: What could happen to the portfolio decision if NVIDIA-related valuation risk affected the return assumption for VTI?

For the baseline sensitivity, I assume NVIDIA represents 7.5% of VTI. I apply the valuation gap to that assumed exposure, which reduces VTI's historical return input from 12.30% to 8.90%.

I want to be clear: that haircut is a hypothetical sensitivity, not a proven way to turn a valuation gap into an annual ETF return forecast.

With the lower VTI return input, the optimizer needs more equity exposure to clear the 6.5% hurdle. The resulting scenario shifts to 45% SGOV and 55% VTI, with a modeled return of 6.62% and volatility of 8.76%.

That volatility exceeds our 8% review trigger. It is the volatility of the integrated scenario; it does not mean that the original 65/35 portfolio has 8.76% volatility. And the 45/55 mix is a scenario output, not a recommendation to rebalance.

The concentration stress helps explain why I do not want to make a decision from one assumed exposure.

At a 10% WACC, the model remains feasible through a 10% assumed AI exposure, but becomes infeasible at 12.5% and above on this grid. At the app's 25% concentration stress, there is no feasible mix that meets the model's requirements.

That is a warning about the sensitivity of this model to its assumptions. It is not a claim that VTI actually has a verified 25% NVIDIA weight, or that the foundation's real portfolio would necessarily behave this way.

I also built in a generative AI committee critic. Its job is to challenge the analysis and summarize risks using the pipeline's results. It does not make the allocation decision.

The app checks the response for unsupported numbers, certain contradictions with the model's decision, and missing sections. For example, the red-team test introduces a fake NVIDIA target and return that were not calculated by the pipeline, and the guard flags those numbers.

Those checks help catch specific problems, but they do not prove that every AI response is correct. A person still has to review the critique and the underlying assumptions.

So, what would I need before bringing the pilot back for approval?

First, I would reconcile the dates and review the inputs. The NVIDIA reference price is from September 10, 2026, while the ETF history runs through October 2026. Those inputs do not share the same as-of date.

Second, I would verify the relevant exposure assumptions and challenge the return haircut. The assumed 7.5% weight and the bridge from valuation gap to VTI return need independent review before they can support an investment decision.

Third, I would ask the committee to resolve the risk rules: how the 8% volatility review trigger should be applied, and how the mandate's 10% calendar-year loss rule should guide implementation.

Finally, I would complete an independent cold run of the repository and confirm the controls and results can be reproduced.

A reasonable committee question is: "If the original 65/35 mix meets the return target and has low modeled volatility, why not approve the pilot now?"

My answer is that the standalone result depends on historical estimates, while the integrated scenario shows that a different return assumption can materially change the allocation and push modeled volatility above our review trigger. The sensitivity is not a forecast, but it gives us a reason to validate the assumptions before committing capital.

My ask today is therefore to hold the pilot for validation, defer direct NVDA investment, and reopen the decision after those reviews are complete.

Thank you. I welcome the committee's questions.
