"""Integrated Capstone pipeline connecting Project 1 (NVDA) and Project 2 (Meridian).

Standard library only. Reuses Project 1/dcf.py, portfolio.py, and mandate.py
without altering those standalone artifacts.
"""

from __future__ import annotations

import copy
import importlib.util
from pathlib import Path

import mandate
import portfolio


ROOT_DIR = Path(__file__).resolve().parent
DCF_PATH = ROOT_DIR / "Project 1" / "dcf.py"
PRICES_PATH = ROOT_DIR / "prices.csv"

# Default integration parameters (explicitly labeled assumptions)
DEFAULT_NVDA_WEIGHT_IN_VTI = 0.075  # 7.5% assumed VTI constituent weight for NVDA (decimal)
CSV_RESERVE_ELIGIBLE = {"SGOV", "VGIT"}
CSV_RESERVE_MINIMUM_PCT = 3.0


def load_dcf_module():
    """Load Project 1/dcf.py dynamically (folder name contains a space)."""
    spec = importlib.util.spec_from_file_location("project1_dcf", DCF_PATH)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not locate Project 1 DCF module at {DCF_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_corporate_component(
    wacc: float | None = None,
    terminal_growth: float | None = None,
    market_price: float | None = None,
) -> dict[str, object]:
    """Run Project 1 NVDA FCFF DCF & reverse DCF (inputs in decimal units)."""
    dcf = load_dcf_module()
    active_wacc = dcf.WACC if wacc is None else float(wacc)
    active_tg = dcf.TERMINAL_GROWTH if terminal_growth is None else float(terminal_growth)
    active_price = dcf.TARGET_SHARE_PRICE if market_price is None else float(market_price)

    base_value = dcf.value_per_share(active_wacc, active_tg, dcf.GROWTH_RATES)
    if base_value is None:
        raise ValueError("Terminal growth must be strictly less than WACC.")

    valuation_gap = (base_value - active_price) / active_price  # decimal, e.g. -0.4535
    implied_shift = dcf.solve_uniform_growth_shift(active_price)
    corporate_stance = "Initiate / Hold" if base_value >= active_price else "Watch—defer"

    return {
        "ticker": "NVDA",
        "as_of_filing": "FY2026 10-K (2026-01-25) / Market reference $218.06",
        "base_dcf_per_share_usd": base_value,
        "market_price_usd": active_price,
        "valuation_gap_decimal": valuation_gap,
        "valuation_gap_pct": valuation_gap * 100.0,
        "wacc_decimal": active_wacc,
        "wacc_pct": active_wacc * 100.0,
        "terminal_growth_pct": active_tg * 100.0,
        "implied_growth_shift_pct": implied_shift * 100.0,
        "corporate_stance": corporate_stance,
        "direct_issuer_cap_pct": mandate.ISSUER_LIMIT,
    }


def translate_corporate_to_vti_return(
    historical_vti_return_pct: float,
    corporate_output: dict[str, object],
    nvda_weight_in_vti: float = DEFAULT_NVDA_WEIGHT_IN_VTI,
) -> dict[str, float]:
    """Convert Project 1 NVDA valuation gap (decimal) into a Project 2 VTI return adjustment (pct pts).

    Interface boundary:
      - Project 1 passes `valuation_gap_decimal` (e.g., -0.4535) and `wacc_pct` (10.0%).
      - Project 2 expects annual return inputs in percentage points (e.g., 12.30).
      - When NVDA trades below DCF intrinsic value (gap >= 0), no haircut is applied.
      - When NVDA trades above DCF intrinsic value (gap < 0), VTI's forward expected
        return is penalized by `nvda_weight_in_vti * abs(valuation_gap_pct)`.
    """
    gap_pct = float(corporate_output["valuation_gap_pct"])
    if gap_pct < 0:
        haircut_pct = float(nvda_weight_in_vti) * abs(gap_pct)
    else:
        haircut_pct = 0.0

    adjusted_vti_return_pct = float(historical_vti_return_pct) - haircut_pct
    return {
        "historical_vti_return_pct": float(historical_vti_return_pct),
        "nvda_weight_in_vti_pct": float(nvda_weight_in_vti) * 100.0,
        "valuation_haircut_pct": haircut_pct,
        "adjusted_vti_return_pct": adjusted_vti_return_pct,
    }


def run_integrated_pipeline(
    prices_bytes: bytes | None = None,
    use_last_36: bool = False,
    wacc: float | None = None,
    market_price: float | None = None,
    nvda_weight_in_vti: float = DEFAULT_NVDA_WEIGHT_IN_VTI,
    objective_return_pct: float = portfolio.OBJECTIVE_RETURN,
    reserve_minimum_pct: float = CSV_RESERVE_MINIMUM_PCT,
) -> dict[str, object]:
    """Run Project 1 corporate DCF, pass valuation signal to Project 2, and compare allocations."""
    raw_bytes = PRICES_PATH.read_bytes() if prices_bytes is None else prices_bytes
    base_sleeves, base_corr = portfolio.estimate_from_csv(raw_bytes, last_36_months=use_last_36)

    corporate = run_corporate_component(wacc=wacc, market_price=market_price)
    handoff = translate_corporate_to_vti_return(
        base_sleeves["VTI"]["expected_return"],
        corporate,
        nvda_weight_in_vti=nvda_weight_in_vti,
    )

    unadjusted_mix = portfolio.lowest_risk_mix(
        base_sleeves,
        base_corr,
        objective_return_pct,
        CSV_RESERVE_ELIGIBLE,
        reserve_minimum_pct,
    )

    adjusted_sleeves = copy.deepcopy(base_sleeves)
    adjusted_sleeves["VTI"]["expected_return"] = handoff["adjusted_vti_return_pct"]
    integrated_mix = portfolio.lowest_risk_mix(
        adjusted_sleeves,
        base_corr,
        objective_return_pct,
        CSV_RESERVE_ELIGIBLE,
        reserve_minimum_pct,
    )

    if integrated_mix is None:
        action = "REJECT / NO FEASIBLE MIX"
    elif integrated_mix["volatility"] > 8.0 or corporate["corporate_stance"] == "Watch—defer":
        action = "BOUNDED PILOT / DEFER SCALING (Watch NVDA valuation drag)"
    else:
        action = "PILOT WITHIN MANDATE"

    return {
        "corporate": corporate,
        "handoff": handoff,
        "unadjusted_sleeves": base_sleeves,
        "adjusted_sleeves": adjusted_sleeves,
        "unadjusted_mix": unadjusted_mix,
        "integrated_mix": integrated_mix,
        "recommended_action": action,
        "system_verdict": "REVISE / HOLD FOR VALIDATION (Week 15 Integration Skeleton)",
    }


def main() -> None:
    result = run_integrated_pipeline()
    corp = result["corporate"]
    handoff = result["handoff"]
    unadj = result["unadjusted_mix"]
    integ = result["integrated_mix"]

    print("=" * 72)
    print("CAPSTONE INTEGRATION SKELETON — NVDA (P1) -> MERIDIAN PORTFOLIO (P2)")
    print("Education demonstration, not investment advice.")
    print("=" * 72)
    print(f"[Corporate P1] NVDA DCF: ${corp['base_dcf_per_share_usd']:.2f} vs Price: ${corp['market_price_usd']:.2f}")
    print(f"[Corporate P1] Valuation gap: {corp['valuation_gap_pct']:+.2f}% | WACC: {corp['wacc_pct']:.2f}% | Stance: {corp['corporate_stance']}")
    print(f"[Corporate P1] Direct single-issuer IPS cap (mandate.py): {corp['direct_issuer_cap_pct']:.1f}%")
    print("-" * 72)
    print(f"[Interface]    Unadjusted VTI Return (60m CSV): {handoff['historical_vti_return_pct']:.2f}%")
    print(f"[Interface]    NVDA VTI weight ({handoff['nvda_weight_in_vti_pct']:.1f}%) x |gap| haircut: -{handoff['valuation_haircut_pct']:.2f} pts")
    print(f"[Interface]    Valuation-Adjusted VTI Return:   {handoff['adjusted_vti_return_pct']:.2f}%")
    print("-" * 72)
    if unadj:
        print(f"[Standalone P2] Weights: {unadj['weights']} | Return: {unadj['expected_return']:.2f}% | Vol: {unadj['volatility']:.2f}%")
    if integ:
        print(f"[Integrated]    Weights: {integ['weights']} | Return: {integ['expected_return']:.2f}% | Vol: {integ['volatility']:.2f}%")
    else:
        print("[Integrated]    No qualifying mix meets the 6.5% objective after corporate valuation haircut.")
    print("-" * 72)
    print(f"Finance Action: {result['recommended_action']}")
    print(f"System Verdict: {result['system_verdict']}")


if __name__ == "__main__":
    main()
