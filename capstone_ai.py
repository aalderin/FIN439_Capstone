"""Load-bearing Generative AI Committee Critic & Output Guard for the Capstone.

Uses Purdue GenAI Studio's OpenAI-compatible API (standard library urllib only)
with a deterministic manual-protocol fallback and strict numeric/decision guards.
"""

from __future__ import annotations

import json
import os
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


DEFAULT_BASE_URL = "https://genai.rcac.purdue.edu/api"
DEFAULT_MODEL = "llama3.1:latest"


def load_local_env(env_path: str = ".env") -> None:
    """Populate os.environ from a local .env file if present without overriding existing vars."""
    if not os.path.exists(env_path):
        return
    with open(env_path, encoding="utf-8") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ and value:
                os.environ[key] = value


def build_committee_prompt(result: dict[str, object]) -> str:
    """Build the evidence-bound prompt passed to Purdue GenAI Studio (or manual protocol)."""
    corp = result["corporate"]
    handoff = result["handoff"]
    unadj = result["unadjusted_mix"]
    integ = result["integrated_mix"]

    unadj_line = (
        f"Weights {unadj['weights']}, Return {unadj['expected_return']:.2f}%, "
        f"Vol {unadj['volatility']:.2f}%, Reserve {unadj['reserve_eligible_weight']:.1f}%"
        if unadj
        else "INFEASIBLE (None)"
    )
    integ_line = (
        f"Weights {integ['weights']}, Return {integ['expected_return']:.2f}%, "
        f"Vol {integ['volatility']:.2f}%, Reserve {integ['reserve_eligible_weight']:.1f}%"
        if integ
        else "INFEASIBLE (None — no grid portfolio clears the 6.50% objective)"
    )

    return (
        "You are an independent risk challenger advising the Meridian Foundation Investment Committee.\n"
        "STRICT RULE: Cite ONLY numbers printed in the Verified Quantitative Facts block below. "
        "Do NOT invent any external price targets, percentages, dates, or dollar amounts.\n\n"
        "=== VERIFIED QUANTITATIVE FACTS ===\n"
        f"- Corporate (Project 1 NVDA DCF): Base DCF = ${corp['base_dcf_per_share_usd']:.2f}/sh; "
        f"Market Price = ${corp['market_price_usd']:.2f}/sh; Valuation Gap = {corp['valuation_gap_pct']:+.2f}%; "
        f"WACC = {corp['wacc_pct']:.2f}%; Implied Reverse-DCF Shift = {corp['implied_growth_shift_pct']:+.2f}%; "
        f"Corporate Stance = {corp['corporate_stance']}; IPS Single-Issuer Cap = {corp['direct_issuer_cap_pct']:.1f}%.\n"
        f"- Cross-Component Handoff: Historical VTI Return = {handoff['historical_vti_return_pct']:.2f}%; "
        f"Assumed NVDA/AI Weight in VTI = {handoff['nvda_weight_in_vti_pct']:.1f}%; "
        f"Valuation Haircut = -{handoff['valuation_haircut_pct']:.2f} pts; "
        f"Adjusted VTI Return = {handoff['adjusted_vti_return_pct']:.2f}%.\n"
        f"- Standalone Project 2 Mix: {unadj_line}.\n"
        f"- Integrated Capstone Mix: {integ_line}.\n"
        f"- Recommended Finance Action: {result['recommended_action']}.\n"
        f"- System Governance Verdict: {result['system_verdict']}.\n\n"
        "=== TASK ===\n"
        "Write a concise 3-part Committee Risk Brief (under 220 words):\n"
        "1. Cross-Component Tension: Explain why the Project 1 corporate DCF result challenges Project 2's baseline.\n"
        "2. Unmodeled Qualitative Risks: Name two qualitative/governance risks (e.g., mega-cap AI capex correlation, "
        "cash-conversion gap from 10-K filings, or the unresolved calendar-year loss rule) without inventing numbers.\n"
        "3. Committee Challenge Question: Pose one sharp, decision-reversing question for the analyst."
    )


def build_committee_qa_prompt(result: dict[str, object], question: str) -> str:
    """Build an evidence-bound prompt answering one skeptical committee question."""
    base_prompt = build_committee_prompt(result).split("=== TASK ===")[0]
    sleeves = result.get("adjusted_sleeves", {})
    sgov_ret = sleeves.get("SGOV", {}).get("expected_return")
    sgov_note = f"- Active SGOV Expected Return: {float(sgov_ret):.2f}%.\n" if sgov_ret is not None else ""
    return (
        f"{base_prompt}"
        f"{sgov_note}\n"
        "=== COMMITTEE SCEPTIC QUESTION ===\n"
        f"{question.strip()}\n\n"
        "=== TASK ===\n"
        "Answer the committee question directly in 3-5 crisp sentences. "
        "Cite ONLY numbers present in the Verified Quantitative Facts above, state clearly if a claim cannot "
        "be established from the model alone, and do not invent external statistics."
    )


def fetch_available_models(api_key: str, base_url: str = DEFAULT_BASE_URL) -> list[str]:
    """Query Purdue GenAI Studio /models endpoint for hosted model IDs."""
    request = Request(
        f"{base_url.rstrip('/')}/models",
        headers={"Authorization": f"Bearer {api_key}", "User-Agent": "FIN43900-Capstone/1.0"},
    )
    with urlopen(request, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if isinstance(payload, dict) and "data" in payload:
        return [str(item["id"]) for item in payload["data"] if isinstance(item, dict) and "id" in item]
    if isinstance(payload, list):
        return [str(item.get("id", item)) for item in payload]
    return []


def call_purdue_genai(
    prompt: str,
    api_key: str,
    model: str = DEFAULT_MODEL,
    base_url: str = DEFAULT_BASE_URL,
) -> str:
    """Invoke Purdue GenAI Studio chat completions API and return assistant text."""
    if not api_key.strip():
        raise ValueError("Missing GENAI_API_KEY. Set it in .env, environment, or the sidebar—or use Manual Protocol mode.")

    url = f"{base_url.rstrip('/')}/chat/completions"
    body = json.dumps({
        "model": model.strip() or DEFAULT_MODEL,
        "messages": [
            {"role": "system", "content": "You are a disciplined buy-side risk reviewer. Never invent numbers."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
    }).encode("utf-8")

    request = Request(
        url,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key.strip()}",
            "Content-Type": "application/json",
            "User-Agent": "FIN43900-Capstone/1.0",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=45) as response:
            payload = json.loads(response.read().decode("utf-8"))
        return str(payload["choices"][0]["message"]["content"]).strip()
    except (HTTPError, URLError, TimeoutError, KeyError, IndexError, ValueError) as error:
        raise RuntimeError(f"Purdue GenAI Studio API call failed: {error}") from error


def allowed_numbers(result: dict[str, object]) -> set[float]:
    """Collect every exact number computed or configured by capstone_pipeline.py."""
    corp = result["corporate"]
    handoff = result["handoff"]
    allowed: set[float] = {
        0.0, 1.0, 2.0, 3.0, 6.5, 10.0,  # structural ordinals & mandate constants
        round(float(corp["base_dcf_per_share_usd"]), 2),
        round(float(corp["market_price_usd"]), 2),
        round(abs(float(corp["valuation_gap_pct"])), 2),
        round(float(corp["wacc_pct"]), 2),
        round(float(corp["terminal_growth_pct"]), 2),
        round(abs(float(corp["implied_growth_shift_pct"])), 2),
        round(float(corp["direct_issuer_cap_pct"]), 1),
        round(float(handoff["historical_vti_return_pct"]), 2),
        round(float(handoff["nvda_weight_in_vti_pct"]), 1),
        round(float(handoff["valuation_haircut_pct"]), 2),
        round(float(handoff["adjusted_vti_return_pct"]), 2),
    }

    for sleeve_key in ("unadjusted_sleeves", "adjusted_sleeves"):
        sleeves = result.get(sleeve_key)
        if isinstance(sleeves, dict):
            for metrics in sleeves.values():
                if isinstance(metrics, dict):
                    allowed.add(round(float(metrics["expected_return"]), 2))
                    allowed.add(round(float(metrics["volatility"]), 2))

    for mix_key in ("unadjusted_mix", "integrated_mix"):
        mix = result.get(mix_key)
        if isinstance(mix, dict):
            allowed.add(round(float(mix["expected_return"]), 2))
            allowed.add(round(float(mix["volatility"]), 2))
            allowed.add(round(float(mix["reserve_eligible_weight"]), 1))
            for weight in mix["weights"].values():
                allowed.add(round(float(weight), 1))
    return allowed


def validate_ai_response(
    ai_text: str,
    result: dict[str, object],
    require_all_sections: bool = True,
) -> dict[str, object]:
    """Guardrail verifying numeric grounding, structural coverage, and decision consistency."""
    text = (ai_text or "").strip()
    if not text:
        return {
            "passed": False,
            "unprinted_numbers": [],
            "contradictions": ["Empty AI response."],
            "missing_sections": ["Cross-Component Tension", "Risks", "Challenge Question"] if require_all_sections else [],
        }

    # 1. Numeric grounding check (mirrors Skill/buffett_app.py regex guard)
    allowed = allowed_numbers(result)
    unprinted: list[str] = []
    # Ignore standard filing/document identifiers like "10-K", "Project 1", "Project 2"
    scrubbed = re.sub(r"\b(?:Project\s+[12]|10-[KQ]|FIN\s*43900)\b", "", text, flags=re.IGNORECASE)
    for match in re.finditer(r"(?<![\w.])\d[\d,]*(?:\.\d+)?%?", scrubbed):
        token = match.group()
        value = float(token.rstrip("%").replace(",", ""))
        if not any(abs(value - ref) < 0.051 for ref in allowed):
            unprinted.append(token)
    unprinted = sorted(set(unprinted), key=lambda item: (float(item.rstrip("%").replace(",", "")), item))

    # 2. Finance logic / feasibility contradiction check
    contradictions: list[str] = []
    lower = text.lower()
    if result.get("integrated_mix") is None:
        if any(phrase in lower for phrase in ("recommend adopting", "full adoption", "allocate immediately")):
            contradictions.append("AI recommended adopting/allocating even though integrated portfolio is INFEASIBLE.")
    if "Watch" in str(result["corporate"]["corporate_stance"]):
        if any(phrase in lower for phrase in ("initiate nvda", "buy nvda directly")):
            contradictions.append("AI recommended buying NVDA directly despite Project 1 'Watch—defer' stance.")

    # 3. Structural coverage check (enforced for the 3-part brief, optional for direct Q&A)
    missing_sections: list[str] = []
    if require_all_sections:
        if not any(word in lower for word in ("tension", "dcf", "valuation", "disagree", "contrast", "gap")):
            missing_sections.append("Cross-Component Tension")
        if not any(word in lower for word in ("risk", "limitation", "correlation", "cash", "loss")):
            missing_sections.append("Qualitative / Unmodeled Risks")
        if "?" not in text:
            missing_sections.append("Committee Challenge Question (expected a question mark)")

    passed = not unprinted and not contradictions and not missing_sections
    return {
        "passed": passed,
        "unprinted_numbers": unprinted,
        "contradictions": contradictions,
        "missing_sections": missing_sections,
    }
