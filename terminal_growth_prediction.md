# Prediction: lowering terminal growth from 3% to 2%

Written before running anything. I worked the numbers out by hand from the formulas in dcf.py and capstone_pipeline.py. Doing the same math on the baseline gives $119.17, which matches the interface audit, so I trust it. Educational only, not investment advice.

## What I'm changing

Terminal growth in the Project 1 DCF, from 3.00% to 2.00%. Everything else stays the same: WACC 10%, price $218.06, NVDA weight in VTI 7.5%, VTI historical return 12.30%, SGOV 3.83%, mandate hurdle 6.5%.

I picked this because the terminal value is about 76% of the DCF's enterprise value, and the denominator (WACC minus g) is only 7%, so it should be the touchiest input in the corporate model. What I want to know is whether that sensitivity actually shows up in the committee's decision once it goes through the bridge.

## What I expect to happen

Terminal value drops by about 13%, which takes the DCF from $119.17 to roughly $107 per share. Against the $218.06 price, the gap goes from about -45% to about -51%.

The bridge multiplies that gap by the 7.5% weight, so the haircut grows from 3.40 points to about 3.81. VTI's adjusted return falls from 8.90% to about 8.49%, which is still above the 6.5% hurdle, so the mandate is still feasible.

To clear 6.5% the portfolio needs about 57% in VTI instead of 53%. On the 5% grid that means the optimal mix moves from 45/55 SGOV/VTI to 40/60, and volatility goes from 8.76% to somewhere around 9.5%. VGIT and VCIT shouldn't show up in the mix since they return less than SGOV (0.12% and 1.19%).

| | Baseline (3%) | Predicted (2%) |
| :--- | :---: | :---: |
| DCF per share | $119.17 | about $107 |
| Valuation gap | -45.35% | about -51% |
| Haircut | -3.40 pts | about -3.81 pts |
| Adjusted VTI return | 8.90% | about 8.49% |
| Optimal mix | 45 SGOV / 55 VTI | 40 SGOV / 60 VTI |
| Volatility | 8.76% | about 9.5% |

One way to think about the size of this: cutting terminal growth by a full point does the same damage as raising the NVDA weight from 7.5% to about 8.4%.

## What it means for the committee

I don't think the recommendation changes. The pipeline would still say hold the pilot and defer direct NVDA, and the corporate stance stays "Watch-defer." What changes is the price of the same decision: one more step into equities and roughly three quarters of a point more volatility.

Volatility was already over the 8% review trigger at baseline (8.76%), so this makes an existing breach worse instead of creating a new one. The pipeline's action label only checks whether a feasible mix exists, so it wouldn't show the volatility problem at all.

The bigger takeaway is that the most sensitive DCF input barely matters for the portfolio, because every gap gets scaled down by the 7.5% weight. Even at 0% terminal growth I'd expect the mix to stay feasible (adjusted VTI around 7.9%, about 70% in VTI). The mandate only becomes infeasible if the weight goes above roughly 12.8%. So the weight assumption matters a lot more than the DCF assumption, and it's the one nobody has verified.

## A second thing I expect to see

While reading the code I noticed that run_corporate_component takes a terminal_growth override and uses it for the base valuation, but then calls solve_uniform_growth_shift, which only takes a price and reads the module's own WACC and TERMINAL_GROWTH constants. If that's right, the reverse DCF growth shift will still read +17.02% after I change terminal growth, even though the valuation moved. The correct number should be higher, maybe around 19% (rough guess), since a lower terminal growth means the price needs more growth during the five explicit years to make sense.

The same thing would happen with a WACC override, so the 9% WACC scenario in the audit probably had a stale reverse DCF number too. Also, run_integrated_pipeline doesn't take terminal_growth, so I have to call run_corporate_component directly.

## How I'll check

```python
import copy
import capstone_pipeline as cp
import portfolio

base = cp.run_integrated_pipeline()
corp = cp.run_corporate_component(terminal_growth=0.02)
h = cp.translate_corporate_to_vti_return(
    base["unadjusted_sleeves"]["VTI"]["expected_return"], corp)
sleeves = copy.deepcopy(base["unadjusted_sleeves"])
sleeves["VTI"]["expected_return"] = h["adjusted_vti_return_pct"]
mix = portfolio.lowest_risk_mix(
    sleeves, base["correlations"], portfolio.OBJECTIVE_RETURN,
    cp.CSV_RESERVE_ELIGIBLE, cp.CSV_RESERVE_MINIMUM_PCT)

print(corp["base_dcf_per_share_usd"], corp["valuation_gap_pct"], corp["implied_growth_shift_pct"])
print(h)
print(mix)
```

I'll call the prediction right if the DCF lands between $105 and $110, adjusted VTI return is between 8.3% and 8.7%, the mix is 60% VTI, volatility is above 9%, and the reverse DCF shift still says 17.02. I'll call it wrong if the allocation stays at 55% VTI, the mix becomes infeasible, or the reverse DCF shift changes.
