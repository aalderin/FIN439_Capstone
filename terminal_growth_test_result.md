# Locked changed-input test — terminal growth result

I committed my prediction in [f6b1a2c](https://github.com/aalderin/FIN439_Capstone/commit/f6b1a2c) on December 3, 2026 at 3:55:57 p.m. Eastern, before this test was run. My committed [prediction](terminal_growth_prediction.md) contains the exact test code and acceptance criteria. OpenAI Codex ran that code locally after checking the commit; it did not author the locked prediction.

| Measure | Baseline: 3% growth | Prediction: 2% growth | Actual: 2% growth |
| --- | --- | --- | --- |
| DCF value | $119.17/share | approximately $107 | $107.28/share |
| Valuation gap | −45.35% | approximately −51% | −50.80% |
| VTI haircut | 3.40 percentage points | approximately 3.81 points | 3.81 points |
| Adjusted VTI return | 8.90% | approximately 8.49% | 8.49% |
| Scenario mix | 45% SGOV / 55% VTI | 40% / 60% | 40% / 60% |
| Modeled volatility | 8.76% | approximately 9.5% | 9.54% |
| Reverse-DCF shift displayed | +17.02% | unchanged at +17.02% | +17.02% |

The direction, numerical ranges and displayed reverse-DCF behavior matched the prediction. The changed mix remains feasible, with a modeled expected return of 6.62%, but exceeds the 8% review trigger. The committee decision remains hold the pilot for validation and defer direct NVDA; this is a scenario rather than a forecast of actual portfolio risk.

**Defect found in the original run:** The unchanged reverse-DCF shift did not mean the correct shift was unchanged. The reverse solver used its default terminal growth and WACC rather than the overrides supplied to `run_corporate_component`. The test assembled the changed corporate output and portfolio handoff manually because `run_integrated_pipeline` does not expose a terminal-growth argument; it did not change the app's default scenario.

**Subsequent correction:** After the locked test, I updated the solver and pipeline to pass the active WACC and terminal growth. With 2% terminal growth, the corrected shift is **+20.40 percentage points**, not +17.02. The baseline remains +17.02; the 9% WACC scenario produces +12.21. Substituting each shift back into the DCF reproduced the $218.06 target within $0.000001 per share. The original test results above remain the observed pre-fix results.
