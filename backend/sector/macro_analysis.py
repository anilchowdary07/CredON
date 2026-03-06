"""
macro_analysis.py – Macro-economic context analysis for credit decisions.

Tracks key Indian macro indicators that influence corporate credit risk:
RBI policy rates, inflation, GDP growth, credit growth, FX rates.
"""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


# ── Static Macro Snapshot (Updated Q1 2025) ───────────────────────────────────
# In production, these would be fetched from RBI/MOSPI APIs
MACRO_SNAPSHOT = {
    "as_of": "March 2025",
    "repo_rate_pct": 6.25,
    "cpi_inflation_pct": 4.8,
    "gdp_growth_pct": 6.5,
    "bank_credit_growth_pct": 14.2,
    "iip_growth_pct": 3.5,
    "wpi_inflation_pct": 1.6,
    "current_account_deficit_gdp_pct": 1.7,
    "gross_npa_ratio_pct": 3.1,
    "net_npa_ratio_pct": 0.7,
    "credit_deposit_ratio_pct": 79.2,
    "usd_inr": 84.2,
    "10yr_gsec_yield_pct": 6.82,
}

# ── Macro Risk Thresholds ─────────────────────────────────────────────────────
MACRO_RISK_THRESHOLDS = {
    "repo_rate_high": 7.0,       # > 7% = tighter monetary conditions
    "inflation_high": 6.0,       # > 6% = RBI ceiling breach
    "gdp_growth_low": 5.0,       # < 5% = slowdown
    "npa_ratio_high": 5.0,       # > 5% = systemic banking stress
    "credit_growth_low": 8.0,    # < 8% = contraction
}


def get_macro_environment() -> Dict[str, Any]:
    """
    Return current macro environment assessment.
    Computes a macro risk score (0-100, higher = better economic conditions).
    """
    m = MACRO_SNAPSHOT
    score = 100
    flags = []
    findings = []

    # Rate environment
    if m["repo_rate_pct"] > MACRO_RISK_THRESHOLDS["repo_rate_high"]:
        score -= 10
        flags.append("high_interest_rates")
        findings.append(f"Repo rate at {m['repo_rate_pct']}% – tight monetary policy.")

    # Inflation
    if m["cpi_inflation_pct"] > MACRO_RISK_THRESHOLDS["inflation_high"]:
        score -= 15
        flags.append("high_inflation")
        findings.append(f"CPI above RBI upper bound: {m['cpi_inflation_pct']}%.")

    # GDP growth
    if m["gdp_growth_pct"] < MACRO_RISK_THRESHOLDS["gdp_growth_low"]:
        score -= 20
        flags.append("economic_slowdown")
        findings.append(f"GDP growth below 5%: {m['gdp_growth_pct']}%.")

    # NPA ratio
    if m["gross_npa_ratio_pct"] > MACRO_RISK_THRESHOLDS["npa_ratio_high"]:
        score -= 15
        flags.append("banking_stress")
        findings.append(f"Gross NPA ratio elevated: {m['gross_npa_ratio_pct']}%.")

    # Positive signals
    if m["gdp_growth_pct"] >= 6.5:
        findings.append(f"Robust GDP growth at {m['gdp_growth_pct']}% – supportive macro.")

    if m["gross_npa_ratio_pct"] <= 3.5:
        findings.append(f"Banking system NPA at healthy {m['gross_npa_ratio_pct']}%.")

    macro_score = max(0, score)
    macro_risk = (
        "HIGH" if macro_score < 50
        else "MEDIUM" if macro_score < 70
        else "LOW"
    )

    return {
        "macro_snapshot": m,
        "macro_score": macro_score,
        "macro_risk": macro_risk,
        "macro_flags": flags,
        "findings": findings,
        "base_lending_rate_estimate": round(m["repo_rate_pct"] + 3.5, 2),  # Typical spread
    }


def compute_interest_rate_sensitivity(
    total_debt: float,
    floating_rate_pct: float = 70.0,
    rate_change_bps: int = 100,
) -> Dict[str, Any]:
    """
    Estimate borrower sensitivity to interest rate changes.

    Args:
        total_debt: total outstanding borrowings (₹)
        floating_rate_pct: % of debt on floating rates
        rate_change_bps: hypothetical rate change in basis points
    """
    floating_debt = total_debt * floating_rate_pct / 100
    additional_annual_cost = floating_debt * rate_change_bps / 10000

    return {
        "floating_rate_debt": round(floating_debt, 2),
        "rate_change_bps": rate_change_bps,
        "additional_annual_interest": round(additional_annual_cost, 2),
        "sensitivity_comment": (
            f"A {rate_change_bps}bps rate increase adds ₹{additional_annual_cost:,.0f} "
            "p.a. to interest cost."
        ),
    }


def assess_forex_risk(
    export_revenue_pct: float = 0.0,
    forex_debt_pct: float = 0.0,
) -> Dict[str, Any]:
    """
    Assess foreign exchange risk for companies with export income or forex debt.
    """
    risk_flags = []
    findings = []

    if forex_debt_pct > 30:
        risk_flags.append("high_forex_debt")
        findings.append(
            f"High ECB/forex exposure ({forex_debt_pct:.0f}% of debt) – "
            "natural hedge or hedging policy required."
        )

    if export_revenue_pct > 50:
        findings.append(
            f"Significant export exposure ({export_revenue_pct:.0f}% of revenue) – "
            "USD/INR rate fluctuation is a key risk."
        )
        if forex_debt_pct == 0:
            findings.append("Export income provides natural hedge for forex debt (if any).")

    net_exposure = abs(export_revenue_pct - forex_debt_pct)

    return {
        "export_revenue_pct": export_revenue_pct,
        "forex_debt_pct": forex_debt_pct,
        "net_forex_exposure_pct": round(net_exposure, 1),
        "hedging_required": forex_debt_pct > 20 or export_revenue_pct > 30,
        "risk_flags": risk_flags,
        "findings": findings,
        "current_usd_inr": MACRO_SNAPSHOT["usd_inr"],
    }
