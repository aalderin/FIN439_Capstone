"""Integrated Capstone Streamlit App Skeleton (Week 15 Prework).

Connects Project 1 (NVDA FCFF DCF) and Project 2 (Meridian Portfolio Optimizer).
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from capstone_pipeline import DEFAULT_NVDA_WEIGHT_IN_VTI, run_integrated_pipeline


st.set_page_config(page_title="Capstone — Integrated Financial Analysis System", layout="wide")
st.title("Integrated Financial Analysis System (Capstone Skeleton)")
st.caption(
    "AI Disclosure: Built with assistance from Google Antigravity for integration scaffolding; "
    "all financial logic, verification, and decisions are the author's own. "
    "Education demonstration, not investment advice."
)

with st.sidebar:
    st.header("Corporate Component (Project 1 — NVDA)")
    wacc_pct = st.number_input("NVDA WACC (%)", value=10.0, min_value=5.0, max_value=20.0, step=0.5)
    market_price = st.number_input("NVDA Market Price ($)", value=218.06, min_value=1.0, step=1.0)
    nvda_weight_pct = st.number_input(
        "Assumed NVDA Weight in VTI (%)",
        value=DEFAULT_NVDA_WEIGHT_IN_VTI * 100.0,
        min_value=0.0,
        max_value=25.0,
        step=0.5,
    )

    st.header("Investment Component (Project 2 — Meridian)")
    objective_pct = st.number_input("Return Objective (%)", value=6.5, min_value=1.0, max_value=15.0, step=0.1)
    reserve_min_pct = st.number_input("Minimum Reserve Weight (%)", value=3.0, min_value=0.0, max_value=100.0, step=1.0)
    use_last_36 = st.toggle("Use last 36 monthly returns", value=False)
    uploaded_prices = st.file_uploader("Optional custom prices (.csv)", type="csv")

raw_bytes = uploaded_prices.getvalue() if uploaded_prices is not None else None

try:
    result = run_integrated_pipeline(
        prices_bytes=raw_bytes,
        use_last_36=use_last_36,
        wacc=wacc_pct / 100.0,
        market_price=market_price,
        nvda_weight_in_vti=nvda_weight_pct / 100.0,
        objective_return_pct=objective_pct,
        reserve_minimum_pct=reserve_min_pct,
    )
except ValueError as error:
    st.error(f"Pipeline error: {error}")
    st.stop()

corp = result["corporate"]
handoff = result["handoff"]
unadj = result["unadjusted_mix"]
integ = result["integrated_mix"]

st.subheader("1. Two-Part Preliminary Committee Decision")
d1, d2 = st.columns(2)
d1.info(f"**Finance / Investment Action:** {result['recommended_action']}")
d2.warning(f"**System Governance Verdict:** {result['system_verdict']}")

st.subheader("2. Corporate-to-Portfolio Interface Handoff")
c1, c2, c3, c4 = st.columns(4)
c1.metric("NVDA Base DCF Value", f"${corp['base_dcf_per_share_usd']:.2f}", f"{corp['valuation_gap_pct']:+.2f}% vs price")
c2.metric("Project 1 Stance", str(corp["corporate_stance"]))
c3.metric("VTI Historical Return", f"{handoff['historical_vti_return_pct']:.2f}%")
c4.metric(
    "Integrated VTI Return",
    f"{handoff['adjusted_vti_return_pct']:.2f}%",
    f"-{handoff['valuation_haircut_pct']:.2f} pts valuation drag",
)

st.subheader("3. Portfolio Comparison: Standalone Project 2 vs. Corporate-Adjusted Capstone")
left, right = st.columns(2)

with left:
    st.markdown("### Standalone Project 2 (Unadjusted CSV)")
    if unadj is None:
        st.warning("No qualifying mix meets the objective.")
    else:
        st.dataframe(
            pd.DataFrame({"Asset": list(unadj["weights"]), "Weight (%)": list(unadj["weights"].values())}),
            hide_index=True,
            width="stretch",
        )
        m1, m2, m3 = st.columns(3)
        m1.metric("Expected Return", f"{unadj['expected_return']:.2f}%")
        m2.metric("Volatility", f"{unadj['volatility']:.2f}%")
        m3.metric("Reserve-Eligible", f"{unadj['reserve_eligible_weight']:.1f}%")

with right:
    st.markdown("### Integrated Capstone (NVDA DCF-Adjusted)")
    if integ is None:
        st.error("No qualifying mix meets the objective after corporate valuation adjustment.")
    else:
        st.dataframe(
            pd.DataFrame({"Asset": list(integ["weights"]), "Weight (%)": list(integ["weights"].values())}),
            hide_index=True,
            width="stretch",
        )
        m1, m2, m3 = st.columns(3)
        m1.metric("Expected Return", f"{integ['expected_return']:.2f}%")
        m2.metric("Volatility", f"{integ['volatility']:.2f}%")
        m3.metric("Reserve-Eligible", f"{integ['reserve_eligible_weight']:.1f}%")

st.subheader("4. Evidence Graph & GenAI Risk Module (Week 15 Studio Targets)")
st.write(
    "Prework skeleton assembled. Next steps in Studio 1 & 2: complete interface audit, "
    "connect Purdue GenAI Studio API risk critique with numeric output guard, and run partner cold review."
)
