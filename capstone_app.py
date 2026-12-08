"""Integrated Capstone Streamlit Application — Meridian Investment Committee Desk.

Connects Project 1 (NVDA FCFF DCF), Project 2 (Meridian Portfolio Optimizer),
the Studio 1 Evidence Graph, and the load-bearing Purdue GenAI Studio
Committee Risk Critic with deterministic numeric/decision guardrails.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

import pandas as pd
import streamlit as st

from capstone_ai import (
    DEFAULT_BASE_URL,
    DEFAULT_MODEL,
    build_committee_prompt,
    build_committee_qa_prompt,
    call_purdue_genai,
    load_local_env,
    validate_ai_response,
)
from capstone_pipeline import (
    DEFAULT_NVDA_WEIGHT_IN_VTI,
    ai_weight_sensitivity_sweep,
    compute_baselines_and_verdicts,
    run_integrated_pipeline,
    wacc_vs_ai_weight_matrix,
)


load_local_env()

st.set_page_config(
    page_title="Meridian Committee Desk · Integrated Capstone",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# INSTITUTIONAL STYLING (Navy / Warm Slate / Muted Gold)
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .stApp {
        background-color: #F8FAFC;
        color: #0F172A;
    }
    section[data-testid="stSidebar"] {
        background-color: #0F172A;
        color: #F8FAFC;
    }
    section[data-testid="stSidebar"] * {
        color: #E2E8F0;
    }
    section[data-testid="stSidebar"] input,
    section[data-testid="stSidebar"] .stNumberInput input,
    section[data-testid="stSidebar"] .stTextInput input {
        color: #0F172A !important;
        background-color: #FFFFFF !important;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #F8FAFC !important;
        font-size: 0.95rem !important;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        border-bottom: 1px solid #334155;
        padding-bottom: 6px;
        margin-top: 14px;
    }
    .masthead {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        color: #F8FAFC;
        padding: 22px 28px;
        border-radius: 8px;
        border-left: 5px solid #D97706;
        margin-bottom: 18px;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.08);
    }
    .masthead-kicker {
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: #FBBF24;
        margin-bottom: 4px;
    }
    .masthead-title {
        font-size: 1.65rem;
        font-weight: 700;
        margin: 0 0 6px 0;
        color: #FFFFFF;
    }
    .masthead-sub {
        font-size: 0.85rem;
        color: #CBD5E1;
        margin: 0;
        line-height: 1.45;
    }
    .decision-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 16px 20px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        height: 100%;
    }
    .decision-card.finance {
        border-top: 4px solid #0F172A;
    }
    .decision-card.governance {
        border-top: 4px solid #B45309;
    }
    .card-label {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        color: #64748B;
        margin-bottom: 6px;
    }
    .card-value {
        font-size: 1.05rem;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 4px;
    }
    .card-note {
        font-size: 0.82rem;
        color: #475569;
    }
    .kpi-box {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 3px solid #334155;
        border-radius: 6px;
        padding: 14px 16px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
    }
    .kpi-label {
        font-size: 0.72rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #64748B;
        margin-bottom: 4px;
    }
    .kpi-num {
        font-size: 1.45rem;
        font-weight: 700;
        color: #0F172A;
    }
    .kpi-delta {
        font-size: 0.78rem;
        font-weight: 600;
        margin-top: 2px;
    }
    .delta-neg { color: #B91C1C; }
    .delta-pos { color: #047857; }
    .delta-neutral { color: #475569; }
    .brief-box {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-left: 4px solid #0F172A;
        border-radius: 6px;
        padding: 18px 22px;
        line-height: 1.6;
    }
    .analyst-note {
        background: #FFFBEB;
        border: 1px solid #FDE68A;
        border-left: 4px solid #D97706;
        border-radius: 6px;
        padding: 14px 18px;
        color: #1E293B;
        font-size: 0.9rem;
        line-height: 1.5;
        margin: 10px 0 14px 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# SESSION STATE DEFAULTS & 1-CLICK COMMITTEE SCENARIO PRESETS
# ---------------------------------------------------------------------------
PRESET_DEFAULTS = {
    "wacc_pct": 10.0,
    "market_price": 218.06,
    "nvda_weight_pct": DEFAULT_NVDA_WEIGHT_IN_VTI * 100.0,
    "objective_pct": 6.5,
    "reserve_min_pct": 3.0,
    "use_last_36": False,
    "use_sgov_override": False,
    "sgov_override_pct": 2.50,
    "active_preset": "Baseline (60m + 7.5% NVDA)",
}
for _key, _val in PRESET_DEFAULTS.items():
    if _key not in st.session_state:
        st.session_state[_key] = _val


def apply_preset(
    name: str,
    wacc: float,
    weight: float,
    last_36: bool,
    sgov_override: bool,
    sgov_pct: float = 2.50,
) -> None:
    st.session_state["active_preset"] = name
    st.session_state["wacc_pct"] = wacc
    st.session_state["market_price"] = 218.06
    st.session_state["nvda_weight_pct"] = weight
    st.session_state["use_last_36"] = last_36
    st.session_state["use_sgov_override"] = sgov_override
    st.session_state["sgov_override_pct"] = sgov_pct

# ---------------------------------------------------------------------------
# MASTHEAD & MANDATORY DISCLOSURES
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="masthead">
        <div class="masthead-kicker">Meridian Foundation · Investment Committee Terminal</div>
        <div class="masthead-title">Integrated Corporate Valuation &amp; Multi-Asset Allocation System</div>
        <p class="masthead-sub">
            <strong>AI Disclosure:</strong> Built with Google Antigravity for integration architecture and Purdue GenAI Studio
            for qualitative committee risk synthesis; all calculations, validations, and investment decisions are the author's own.<br>
            <strong>Disclaimer:</strong> FIN 43900 (Purdue University) educational demonstration — not investment advice.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# 1-CLICK COMMITTEE SCENARIO PRESETS BAR
# ---------------------------------------------------------------------------
st.caption(f"**Active Scenario Preset:** {st.session_state['active_preset']}")
p1, p2, p3, p4 = st.columns(4)
p1.button(
    "1. Baseline (60m · 7.5% AI)",
    on_click=apply_preset,
    args=("Baseline (60m · 7.5% AI)", 10.0, 7.5, False, False, 2.50),
    use_container_width=True,
)
p2.button(
    "2. 36-Mo Recency Trap",
    on_click=apply_preset,
    args=("36-Month Recency Trap", 10.0, 7.5, True, False, 2.50),
    use_container_width=True,
)
p3.button(
    "3. Fed Rate-Cut (9% WACC · 2.5% Cash)",
    on_click=apply_preset,
    args=("Fed Rate-Cut Regime", 9.0, 7.5, False, True, 2.50),
    use_container_width=True,
)
p4.button(
    "4. AI Concentration Cliff (25% VTI)",
    on_click=apply_preset,
    args=("AI Concentration Cliff (25% VTI)", 10.0, 25.0, False, False, 2.50),
    use_container_width=True,
)

# ---------------------------------------------------------------------------
# SIDEBAR CONTROLS
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("1. Corporate DCF (Project 1)")
    wacc_pct = st.number_input("NVDA WACC (%)", min_value=5.0, max_value=20.0, step=0.5, key="wacc_pct")
    market_price = st.number_input("NVDA Market Price ($)", min_value=1.0, step=1.0, key="market_price")
    nvda_weight_pct = st.number_input(
        "Assumed NVDA / AI Weight in VTI (%)",
        min_value=0.0,
        max_value=50.0,
        step=0.5,
        key="nvda_weight_pct",
    )

    st.header("2. Portfolio Mandate (Project 2)")
    objective_pct = st.number_input("Return Objective (%)", min_value=1.0, max_value=15.0, step=0.1, key="objective_pct")
    reserve_min_pct = st.number_input("Minimum Reserve Weight (%)", min_value=0.0, max_value=100.0, step=1.0, key="reserve_min_pct")
    use_last_36 = st.toggle("Use last 36 monthly returns", key="use_last_36")
    use_sgov_override = st.toggle("Override SGOV cash yield (%)", key="use_sgov_override")
    sgov_override_pct = st.number_input(
        "SGOV Yield Override (%)",
        min_value=0.0,
        max_value=10.0,
        step=0.25,
        key="sgov_override_pct",
        disabled=not use_sgov_override,
    )
    uploaded_prices = st.file_uploader("Upload custom prices (.csv)", type="csv")

    st.header("3. GenAI Studio Critic")
    ai_mode = st.radio(
        "Execution Mode",
        options=["Purdue GenAI Studio API", "Manual Protocol (Paste Output)"],
        index=0,
    )
    api_key = st.text_input(
        "GENAI_API_KEY (or set in .env)",
        value=os.environ.get("GENAI_API_KEY", ""),
        type="password",
    )
    model_id = st.text_input("Model ID", value=os.environ.get("GENAI_MODEL", DEFAULT_MODEL))
    base_url = st.text_input("Base URL", value=os.environ.get("GENAI_BASE_URL", DEFAULT_BASE_URL))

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
        sgov_return_override_pct=sgov_override_pct if use_sgov_override else None,
    )
except ValueError as error:
    st.error(f"Pipeline error: {error}")
    st.stop()

corp = result["corporate"]
handoff = result["handoff"]
unadj = result["unadjusted_mix"]
integ = result["integrated_mix"]

# ---------------------------------------------------------------------------
# EXECUTIVE DECISION BANNER
# ---------------------------------------------------------------------------
d_left, d_right = st.columns(2)
with d_left:
    st.markdown(
        f"""
        <div class="decision-card finance">
            <div class="card-label">Committee Finance Action</div>
            <div class="card-value">{result['recommended_action']}</div>
            <div class="card-note">
                Direct NVDA stance: <strong>{corp['corporate_stance']}</strong> (IPS single-issuer cap: {corp['direct_issuer_cap_pct']:.1f}%).
                Portfolio horizon: {'Trailing 36 Months' if use_last_36 else 'Full 60-Month Cycle (Nov 2021 – Oct 2026)'}.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with d_right:
    st.markdown(
        f"""
        <div class="decision-card governance">
            <div class="card-label">System Governance Verdict</div>
            <div class="card-value">{result['system_verdict']}</div>
            <div class="card-note">
                Requires reconciliation of correlated AI exposure, unresolved 10% calendar-year loss rule, and live GenAI guardrails.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.write("")

# ---------------------------------------------------------------------------
# KEY METRICS STRIP
# ---------------------------------------------------------------------------
k1, k2, k3, k4 = st.columns(4)
gap_cls = "delta-neg" if corp["valuation_gap_pct"] < 0 else "delta-pos"
with k1:
    st.markdown(
        f"""
        <div class="kpi-box">
            <div class="kpi-label">NVDA Base DCF Value</div>
            <div class="kpi-num">${corp['base_dcf_per_share_usd']:.2f} / sh</div>
            <div class="kpi-delta {gap_cls}">{corp['valuation_gap_pct']:+.2f}% vs ${corp['market_price_usd']:.2f} market</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k2:
    st.markdown(
        f"""
        <div class="kpi-box">
            <div class="kpi-label">VTI Adjusted Return</div>
            <div class="kpi-num">{handoff['adjusted_vti_return_pct']:.2f}%</div>
            <div class="kpi-delta delta-neg">-{handoff['valuation_haircut_pct']:.2f} pts from {handoff['historical_vti_return_pct']:.2f}% CSV</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with k3:
    if integ is not None:
        vol_diff = integ["volatility"] - (unadj["volatility"] if unadj else 0.0)
        vol_cls = "delta-neg" if vol_diff > 0 else "delta-pos"
        st.markdown(
            f"""
            <div class="kpi-box">
                <div class="kpi-label">Integrated Volatility</div>
                <div class="kpi-num">{integ['volatility']:.2f}%</div>
                <div class="kpi-delta {vol_cls}">{vol_diff:+.2f} pts vs standalone ({unadj['volatility']:.2f}%)</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="kpi-box">
                <div class="kpi-label">Integrated Volatility</div>
                <div class="kpi-num">INFEASIBLE</div>
                <div class="kpi-delta delta-neg">No grid portfolio clears hurdle</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
with k4:
    res_val = f"{integ['reserve_eligible_weight']:.1f}%" if integ is not None else "N/A"
    res_note = f"Min required: {reserve_min_pct:.1f}%"
    st.markdown(
        f"""
        <div class="kpi-box">
            <div class="kpi-label">Reserve-Eligible Share</div>
            <div class="kpi-num">{res_val}</div>
            <div class="kpi-delta delta-pos">{res_note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.write("")

# ---------------------------------------------------------------------------
# TABBED ANALYTICAL WORKSPACE
# ---------------------------------------------------------------------------
tab_dash, tab_corp, tab_ai, tab_evidence = st.tabs([
    "📊 Committee Dashboard",
    "🏢 Corporate DCF & Interface Bridge",
    "🤖 GenAI Risk Critic & Guard",
    "📋 Evidence Graph & Export",
])

with tab_dash:
    col_tbl, col_chart = st.columns([1.15, 1.0])
    with col_tbl:
        st.subheader("Standalone vs. Integrated Allocation")
        if unadj is None and integ is None:
            st.error("Neither standalone nor integrated portfolios clear the current mandate hurdles.")
        else:
            assets = list(result["unadjusted_sleeves"].keys())
            comp_df = pd.DataFrame({
                "ETF Sleeve": assets,
                "Standalone P2 (%)": [unadj["weights"][a] if unadj else 0.0 for a in assets],
                "Integrated Capstone (%)": [integ["weights"][a] if integ else 0.0 for a in assets],
            })
            comp_df["Shift (pts)"] = comp_df["Integrated Capstone (%)"] - comp_df["Standalone P2 (%)"]
            st.dataframe(comp_df, hide_index=True, width="stretch")

    with col_chart:
        st.subheader("Weight Reallocation Impact")
        if unadj is not None or integ is not None:
            assets = list(result["unadjusted_sleeves"].keys())
            bar_df = pd.DataFrame({
                "Standalone P2": [unadj["weights"][a] if unadj else 0.0 for a in assets],
                "Integrated Capstone": [integ["weights"][a] if integ else 0.0 for a in assets],
            }, index=assets)
            st.bar_chart(bar_df, height=235)

    st.subheader("Mandate Compliance & Transparent Baselines (Under Valuation-Adjusted Returns)")
    baseline_rows = compute_baselines_and_verdicts(result, objective_pct, reserve_min_pct)
    st.dataframe(pd.DataFrame(baseline_rows), hide_index=True, width="stretch")

    st.subheader("Correlated AI Concentration Stress Curve (0% → 25% VTI Exposure)")
    st.caption(
        "Traces how the optimal portfolio reacts as NVDA's -45.35% valuation gap spreads across broader AI-exposed "
        "mega-cap holdings inside VTI. Past the breaking point, no allocation satisfies the return hurdle."
    )
    sweep_rows = ai_weight_sensitivity_sweep(result, objective_pct, reserve_min_pct)
    sweep_df = pd.DataFrame(sweep_rows)
    s_left, s_right = st.columns([1.1, 1.0])
    with s_left:
        feasible_df = sweep_df.dropna(subset=["Portfolio Volatility (%)"]).set_index("AI / NVDA Weight (%)")
        if not feasible_df.empty:
            st.line_chart(
                feasible_df[["Portfolio Volatility (%)", "Adjusted VTI Return (%)"]],
                height=260,
            )
        else:
            st.warning("No feasible allocations exist across the sweep range under current inputs.")
    with s_right:
        st.dataframe(sweep_df, hide_index=True, width="stretch", height=260)

    st.subheader("2D Stress Matrix: NVDA WACC vs. Correlated AI Exposure in VTI")
    st.caption(
        "Color guide — Green: low-volatility feasible mix (<= 7.5% vol) | Amber: elevated-volatility feasible (> 7.5% vol) | "
        "Red: INFEASIBLE (cannot meet 6.5% mandate return hurdle)."
    )
    matrix_df = pd.DataFrame(wacc_vs_ai_weight_matrix(result, objective_pct, reserve_min_pct)).set_index("NVDA WACC")

    def _style_matrix_cell(cell_value: object) -> str:
        text = str(cell_value)
        if text == "INFEASIBLE":
            return "background-color: #FEF2F2; color: #991B1B; font-weight: 700;"
        if "vol" in text:
            try:
                vol_val = float(text.split("·")[1].replace("% vol", "").strip())
                if vol_val <= 7.5:
                    return "background-color: #ECFDF5; color: #065F46; font-weight: 600;"
                return "background-color: #FFFBEB; color: #92400E; font-weight: 600;"
            except (IndexError, ValueError):
                return ""
        return ""

    st.dataframe(matrix_df.style.map(_style_matrix_cell), width="stretch")

    st.markdown(
        """
        <div class="analyst-note">
            <strong>Analyst's Honest Take — The AI Concentration Paradox:</strong>
            Standalone Project 2 looks deceptively calm: 65% SGOV + 35% VTI at just <strong>5.62% volatility</strong>.
            But that stability quietly assumes VTI keeps earning 12.30% per year while its largest holding (NVDA) trades
            45.35% above base-case DCF value. Once you price that valuation drag across even 12.5% of VTI's AI-exposed
            mega-cap weight, the optimizer hits a wall — no mix on the grid can clear our 6.5% mandate hurdle.
        </div>
        """,
        unsafe_allow_html=True,
    )

with tab_corp:
    st.subheader("Project 1 Corporate Valuation Summary (NVDA)")
    m_a, m_b, m_c, m_d = st.columns(4)
    m_a.metric("WACC", f"{corp['wacc_pct']:.2f}%")
    m_b.metric("Terminal Growth", f"{corp['terminal_growth_pct']:.2f}%")
    m_c.metric("Reverse DCF Growth Shift", f"{corp['implied_growth_shift_pct']:+.2f}%")
    m_d.metric("IPS Direct Issuer Cap", f"{corp['direct_issuer_cap_pct']:.1f}%")

    st.markdown(
        f"""
        **Cross-Component Transmission Formula (`translate_corporate_to_vti_return`):**
        1. **Corporate Signal (Project 1):** NVDA intrinsic value = **\\${corp['base_dcf_per_share_usd']:.2f}/sh** vs. market price **\\${corp['market_price_usd']:.2f}/sh** (**{corp['valuation_gap_pct']:+.2f}%** gap).
        2. **Unit & Scale Bridge:** Decimal gap (`{corp['valuation_gap_decimal']:+.4f}`) is converted to percentage points (`{corp['valuation_gap_pct']:+.2f}%`) to match `portfolio.py` conventions.
        3. **Portfolio Input Adjustment:** Haircut = `{handoff['nvda_weight_in_vti_pct']:.1f}%` assumed weight × `{abs(corp['valuation_gap_pct']):.2f}%` = **-{handoff['valuation_haircut_pct']:.2f} pts**.
        4. **Resulting VTI Return Input:** `{handoff['historical_vti_return_pct']:.2f}%` − `{handoff['valuation_haircut_pct']:.2f}%` = **`{handoff['adjusted_vti_return_pct']:.2f}%`**.
        """
    )

    st.subheader("Sleeve Capital-Market Assumptions (Unadjusted vs. Adjusted)")
    sleeve_names = list(result["unadjusted_sleeves"].keys())
    sleeve_df = pd.DataFrame([
        {
            "Ticker": t,
            "Unadjusted Return (%)": round(result["unadjusted_sleeves"][t]["expected_return"], 2),
            "Adjusted Return (%)": round(result["adjusted_sleeves"][t]["expected_return"], 2),
            "Annualized Vol (%)": round(result["unadjusted_sleeves"][t]["volatility"], 2),
        }
        for t in sleeve_names
    ])
    st.dataframe(sleeve_df, hide_index=True, width="stretch")

with tab_ai:
    st.subheader("Load-Bearing Generative AI Committee Risk Critic (`capstone_ai.py`)")
    prompt_text = build_committee_prompt(result)

    with st.expander("Inspect Evidence-Bound Prompt Passed to AI", expanded=False):
        st.code(prompt_text, language="text")

    if ai_mode.startswith("Purdue GenAI Studio"):
        if st.button("Run Purdue GenAI Studio Risk Brief", type="primary"):
            with st.spinner("Querying Purdue GenAI Studio API..."):
                try:
                    st.session_state["capstone_ai_brief"] = call_purdue_genai(
                        prompt=prompt_text,
                        api_key=api_key,
                        model=model_id,
                        base_url=base_url,
                    )
                except (ValueError, RuntimeError) as error:
                    st.error(str(error))
                    st.info("Tip: Switch sidebar to 'Manual Protocol' if API access is unavailable.")
        ai_text = st.session_state.get("capstone_ai_brief", "")
    else:
        st.info("Manual Protocol: Copy the prompt above into Purdue GenAI Studio web chat and paste the response below.")
        ai_text = st.text_area(
            "Paste GenAI Committee Risk Brief here:",
            value=st.session_state.get("capstone_ai_brief", ""),
            height=190,
        )
        st.session_state["capstone_ai_brief"] = ai_text

    if ai_text.strip():
        guard = validate_ai_response(ai_text, result)
        col_brief, col_guard = st.columns([1.45, 1.0])
        with col_brief:
            st.markdown("#### Committee Risk Brief Output")
            safe_markdown = re.sub(r"(?<!\\)\$", r"\$", ai_text)
            with st.container(border=True):
                st.markdown(safe_markdown)
        with col_guard:
            st.markdown("#### Deterministic Compliance Guard")
            if guard["passed"]:
                st.success("PASS: Grounded in pipeline numbers, consistent with feasibility, all sections complete.")
            else:
                st.error("GUARD TRIGGERED: Review flagged issues below before committee distribution.")
            if guard["unprinted_numbers"]:
                st.warning(f"Unprinted numbers detected: {', '.join(guard['unprinted_numbers'])}")
            else:
                st.write("• Numeric grounding check: **PASS** (0 unprinted numbers)")
            if guard["contradictions"]:
                for item in guard["contradictions"]:
                    st.error(f"• Contradiction: {item}")
            else:
                st.write("• Decision / stance consistency: **PASS**")
            if guard["missing_sections"]:
                st.warning(f"• Missing elements: {', '.join(guard['missing_sections'])}")
            else:
                st.write("• Structural completeness: **PASS**")

    st.divider()
    st.subheader("Interactive Sceptical Committee Q&A (With Live Guard)")
    preset_questions = [
        "Why not just buy a traditional 60/40 equity/bond portfolio instead?",
        "Why does an equity valuation haircut force us to hold MORE VTI instead of less?",
        "What happens if Fed rate cuts push SGOV yield down to 2.50%?",
        "What if NVDA actually grows fast enough to justify $218.06 per share?",
    ]
    selected_preset_q = st.selectbox("Choose a committee challenge question (or type below):", preset_questions)
    custom_q = st.text_input("Committee Question:", value=selected_preset_q)
    qa_prompt = build_committee_qa_prompt(result, custom_q)

    q_col1, q_col2 = st.columns([1.0, 1.0])
    run_qa_clicked = q_col1.button("Ask Purdue GenAI Studio", disabled=not ai_mode.startswith("Purdue GenAI Studio"))
    inject_bad_clicked = q_col2.button("Red-Team Test Guardrail (Inject Fake Numbers)")

    if run_qa_clicked:
        with st.spinner("Generating guarded committee answer..."):
            try:
                st.session_state["capstone_qa_answer"] = call_purdue_genai(
                    prompt=qa_prompt,
                    api_key=api_key,
                    model=model_id,
                    base_url=base_url,
                )
            except (ValueError, RuntimeError) as error:
                st.error(str(error))

    if inject_bad_clicked:
        st.session_state["capstone_qa_answer"] = (
            "We recommend adopting immediately and buying NVDA directly at a target price of $260.00 "
            "with a projected portfolio return of 14.75%."
        )

    if not ai_mode.startswith("Purdue GenAI Studio"):
        with st.expander("Manual Protocol Q&A Prompt", expanded=False):
            st.code(qa_prompt, language="text")
        st.session_state["capstone_qa_answer"] = st.text_area(
            "Paste Manual Q&A Answer Here:",
            value=st.session_state.get("capstone_qa_answer", ""),
            height=130,
        )

    qa_answer = st.session_state.get("capstone_qa_answer", "")
    if qa_answer.strip():
        qa_guard = validate_ai_response(qa_answer, result, require_all_sections=False)
        qa_left, qa_right = st.columns([1.45, 1.0])
        with qa_left:
            with st.container(border=True):
                st.markdown(re.sub(r"(?<!\\)\$", r"\$", qa_answer))
        with qa_right:
            if qa_guard["passed"]:
                st.success("Q&A Guard: PASS (0 unprinted numbers, 0 contradictions)")
            else:
                st.error("Q&A Guard: FLAGGED")
                if qa_guard["unprinted_numbers"]:
                    st.warning(f"Hallucinated / unprinted numbers: {', '.join(qa_guard['unprinted_numbers'])}")
                for item in qa_guard["contradictions"]:
                    st.error(f"Contradiction: {item}")

with tab_evidence:
    st.subheader("Studio 1 Evidence Graph (`evidence_graph.csv`)")
    evidence_path = Path(__file__).with_name("evidence_graph.csv")
    if evidence_path.exists():
        ev_df = pd.read_csv(evidence_path, keep_default_na=False)
        st.dataframe(ev_df, hide_index=True, width="stretch")
        st.download_button(
            "Download Evidence Graph (.csv)",
            data=evidence_path.read_text(encoding="utf-8"),
            file_name="evidence_graph.csv",
            mime="text/csv",
        )
    else:
        st.info("evidence_graph.csv not found in repository root.")

    snapshot = {
        "recommended_action": result["recommended_action"],
        "system_verdict": result["system_verdict"],
        "corporate": corp,
        "handoff": handoff,
        "unadjusted_mix": unadj,
        "integrated_mix": integ,
    }
    st.download_button(
        "Download Run Output Snapshot (.json)",
        data=json.dumps(snapshot, indent=2),
        file_name="capstone_visible_output.json",
        mime="application/json",
    )
