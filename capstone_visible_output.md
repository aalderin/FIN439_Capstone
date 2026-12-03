# Capstone visible output ? default scenario

Executed locally on December 3, 2026 using `python capstone_pipeline.py`. This is a saved snapshot, not a live quote. See the [pipeline](capstone_pipeline.py), [input prices](prices.csv), and [validation record](docs/validation-and-ai-use.md).

**Finance action:** HOLD PILOT FOR VALIDATION / DEFER DIRECT NVDA  
**System verdict:** REVISE / HOLD FOR VALIDATION (Week 15 Integration Skeleton)

## Material inputs and as-of dates

- NVDA FY2026 10-K fiscal year end: January 25, 2026; reference stock price: $218.06 on September 10, 2026, as recorded in the evidence graph. The filing fiscal year end is not the filing publication date.
- ETF input file: monthly observations dated November 2021 through October 2026; recorded download date October 22, 2026. Dates are asynchronous with the NVDA reference price.
- WACC: 10.00%; terminal growth: 3.00%; assumed NVDA weight in VTI: 7.5%. The weight and return bridge are scenario assumptions.
- Return hurdle: 6.50% annually; reserve minimum: 3.00%; five-percentage-point allocation grid.

## Results

| Measure | Standalone baseline | Assumption-driven integrated scenario |
| --- | --- | --- |
| SGOV / VTI | 65% / 35% | 45% / 55% |
| Expected annual return | 6.79% | 6.62% |
| Modeled annual volatility | 5.62% | 8.76% |
| Reserve eligible | 65.0% | 45.0% |

NVDA DCF: **$119.17/share**, gap **-45.35%**, reverse-DCF shift **+17.02 percentage points**. Historical VTI input: **12.30%**; scenario haircut: **3.40 percentage points**; adjusted input: **8.90%**.

The integrated scenario's modeled volatility exceeds the 8% review trigger. The haircut is a sensitivity, not a verified forecast, and the scenario mix is not an approved trade. The committee should review the assumptions, asynchronous data, and unresolved calendar-year loss rule before deployment. The trigger applies to the scenario, not an observation of baseline volatility.
