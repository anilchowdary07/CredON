"""
risk_weighting.py – Dynamic Risk Weight Adjuster

Modifies agent weights based on sector, loan size, data quality,
and special conditions to produce context-aware credit decisions.
"""
from __future__ import annotations

from typing import Any, Dict
from config import AGENT_WEIGHTS


def get_adjusted_weights(
    sector: str,
    loan_amount: float,
    data_quality: Dict[str, bool],
    special_flags: list[str] | None = None,
) -> Dict[str, float]:
    """
    Return adjusted agent weights given context.

    Parameters
    ----------
    sector : e.g. "real_estate", "it", "steel"
    loan_amount : requested loan in INR
    data_quality : dict indicating which data is available
        {gst_available, bank_available, audited_accounts, etc.}
    special_flags : list of risk flags that may shift weights

    Returns
    -------
    Normalised weight dict (sums to 1.0)
    """
    weights = dict(AGENT_WEIGHTS)  # start with base weights

    # ── Sector adjustments ─────────────────────────────────────────────────────
    sector_lower = sector.lower()
    if sector_lower in ("real_estate", "infrastructure"):
        # Higher collateral and governance risk in these sectors
        weights["governance"] += 0.05
        weights["operational"] += 0.03
        weights["financial_health"] -= 0.05
        weights["sector"] += 0.02

    elif sector_lower in ("it", "fmcg"):
        # Asset-light sectors: cash flow matters more
        weights["cash_flow"] += 0.05
        weights["operational"] -= 0.03
        weights["financial_health"] -= 0.02

    elif sector_lower in ("steel", "auto", "chemicals"):
        # Commodity-exposed: sector and operational risk matter more
        weights["sector"] += 0.04
        weights["operational"] += 0.03
        weights["cash_flow"] -= 0.03
        weights["financial_health"] -= 0.04

    # ── Loan size adjustments ──────────────────────────────────────────────────
    if loan_amount > 5_000_000_000:         # > ₹500 Cr
        # Large exposure → more weight on governance, legal, fraud
        weights["governance"] += 0.05
        weights["legal"] += 0.05
        weights["fraud"] += 0.05
        weights["financial_health"] -= 0.10
        weights["sector"] -= 0.05

    elif loan_amount < 10_000_000:          # < ₹1 Cr (MSME)
        # MSME: proportionally more on cash flow, less on governance
        weights["cash_flow"] += 0.05
        weights["governance"] -= 0.05

    # ── Data availability adjustments ─────────────────────────────────────────
    if not data_quality.get("gst_available") and not data_quality.get("bank_available"):
        # No transaction-level data: reduce fraud weight
        weights["fraud"] -= 0.10
        weights["financial_health"] += 0.10

    if not data_quality.get("audited_accounts"):
        # Unaudited: increase uncertainty discount on financial health
        weights["financial_health"] -= 0.05
        weights["cash_flow"] += 0.03
        weights["governance"] += 0.02

    # ── Special flag overrides ─────────────────────────────────────────────────
    flags = special_flags or []
    if "wilful_defaulter" in flags or "fraud_legal_flag" in flags:
        # Legal and fraud dominate
        weights["legal"] = max(weights["legal"], 0.25)
        weights["fraud"] = max(weights["fraud"], 0.25)

    if "circular_trading_detected" in flags:
        weights["fraud"] = max(weights["fraud"], 0.30)

    # ── Normalize to sum = 1.0 ─────────────────────────────────────────────────
    total = sum(weights.values())
    if total <= 0:
        return dict(AGENT_WEIGHTS)
    return {k: round(v / total, 4) for k, v in weights.items()}


def explain_weight_adjustments(
    original: Dict[str, float],
    adjusted: Dict[str, float],
) -> list[str]:
    """Produce human-readable explanations of weight changes."""
    explanations = []
    for key in original:
        delta = adjusted.get(key, 0) - original.get(key, 0)
        if abs(delta) >= 0.01:
            direction = "increased" if delta > 0 else "decreased"
            explanations.append(
                f"{key.replace('_', ' ').title()} weight {direction} "
                f"from {original[key]:.0%} to {adjusted.get(key, 0):.0%} "
                f"(Δ{delta:+.0%})."
            )
    return explanations
