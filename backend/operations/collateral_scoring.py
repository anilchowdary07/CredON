"""
collateral_scoring.py – Collateral valuation and liquidity scoring.

Evaluates quality of collateral offered against a loan:
security type, marketability, value-to-loan ratio, and encumbrances.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


# Collateral liquidity haircuts (% of market value used as security value)
COLLATERAL_HAIRCUTS = {
    "fdr": 0.95,              # Fixed Deposit Receipt – near cash
    "liquid_mutual_fund": 0.90,
    "listed_equity": 0.60,
    "government_bond": 0.85,
    "commercial_property": 0.65,
    "residential_property": 0.70,
    "industrial_land": 0.60,
    "plant_machinery": 0.50,
    "stock_inventory": 0.40,
    "book_debts": 0.40,
    "agricultural_land": 0.50,
    "vehicles": 0.55,
    "gold": 0.75,
    "intangible": 0.10,       # Patents, trademarks – very low realisability
    "other": 0.45,
}

LIQUIDITY_SCORES = {
    "fdr": 100,
    "liquid_mutual_fund": 95,
    "government_bond": 90,
    "listed_equity": 75,
    "gold": 70,
    "residential_property": 60,
    "commercial_property": 55,
    "industrial_land": 45,
    "plant_machinery": 35,
    "stock_inventory": 30,
    "book_debts": 28,
    "agricultural_land": 25,
    "vehicles": 40,
    "intangible": 5,
    "other": 30,
}


def score_single_collateral(
    collateral_type: str,
    market_value: float,
    encumbrance: float = 0.0,   # Existing charges/mortgages on this asset
) -> Dict[str, Any]:
    """
    Score a single collateral item.

    Returns:
        security_value (after haircut and encumbrance),
        liquidity_score, grade
    """
    ctype = collateral_type.lower().replace(" ", "_")
    haircut = COLLATERAL_HAIRCUTS.get(ctype, COLLATERAL_HAIRCUTS["other"])
    liquidity = LIQUIDITY_SCORES.get(ctype, LIQUIDITY_SCORES["other"])

    net_value = market_value - encumbrance
    security_value = net_value * haircut

    if security_value < 0:
        security_value = 0

    grade = (
        "EXCELLENT" if liquidity >= 85
        else "GOOD" if liquidity >= 65
        else "ACCEPTABLE" if liquidity >= 40
        else "POOR"
    )

    return {
        "collateral_type": ctype,
        "market_value": round(market_value, 2),
        "encumbrance": round(encumbrance, 2),
        "net_value": round(net_value, 2),
        "haircut_pct": round((1 - haircut) * 100, 1),
        "security_value": round(security_value, 2),
        "liquidity_score": liquidity,
        "grade": grade,
    }


def compute_loan_to_value(
    total_security_value: float,
    loan_amount: float,
) -> Dict[str, Any]:
    """
    Loan-to-Value (LTV) ratio assessment.
    LTV = Loan Amount / Security Value

    Lower LTV = better collateral coverage.
    """
    if total_security_value <= 0:
        return {
            "ltv": None,
            "collateral_coverage": None,
            "grade": "POOR",
            "comment": "No collateral / security value is zero.",
        }

    ltv = loan_amount / total_security_value * 100
    coverage = total_security_value / loan_amount * 100

    grade = (
        "EXCELLENT" if ltv <= 50
        else "GOOD" if ltv <= 65
        else "ACCEPTABLE" if ltv <= 80
        else "POOR"
    )

    return {
        "ltv_pct": round(ltv, 1),
        "collateral_coverage_pct": round(coverage, 1),
        "grade": grade,
        "comment": (
            f"LTV {ltv:.1f}% – collateral covers {coverage:.1f}% of loan amount. "
            + ("Strong coverage." if ltv <= 65 else "Thin/insufficient coverage.")
        ),
    }


def compute_collateral_score(
    collaterals: List[Dict[str, Any]],
    loan_amount: float,
) -> Dict[str, Any]:
    """
    Comprehensive collateral scoring.

    Each collateral dict: {type, market_value, encumbrance (optional)}
    """
    if not collaterals:
        return {
            "collateral_score": 20,
            "risk_level": "HIGH",
            "findings": ["No collateral details provided."],
            "total_security_value": 0,
            "ltv_analysis": None,
        }

    scored = [
        score_single_collateral(
            c.get("type", "other"),
            float(c.get("market_value", 0) or 0),
            float(c.get("encumbrance", 0) or 0),
        )
        for c in collaterals
    ]

    total_security = sum(s["security_value"] for s in scored)
    total_market = sum(s["market_value"] for s in scored)
    avg_liquidity = sum(s["liquidity_score"] for s in scored) / len(scored)

    ltv = compute_loan_to_value(total_security, loan_amount)

    # Composite score
    ltv_score = max(0, 100 - (ltv.get("ltv_pct", 100) - 50) * 1.5) if ltv.get("ltv_pct") else 30
    collateral_score = (avg_liquidity * 0.4 + ltv_score * 0.6)

    risk_level = (
        "HIGH" if collateral_score < 40
        else "MEDIUM" if collateral_score < 65
        else "LOW"
    )

    findings = []
    poor_collateral = [s for s in scored if s["grade"] == "POOR"]
    if poor_collateral:
        findings.append(
            f"{len(poor_collateral)} illiquid collateral item(s) – "
            "recovery may be difficult in case of default."
        )
    if ltv.get("ltv_pct") and ltv["ltv_pct"] > 80:
        findings.append("High LTV – collateral barely covers the loan exposure.")
    if not findings:
        findings.append("Collateral quality and coverage is satisfactory.")

    return {
        "total_market_value": round(total_market, 2),
        "total_security_value": round(total_security, 2),
        "avg_liquidity_score": round(avg_liquidity, 1),
        "collateral_score": round(collateral_score, 1),
        "risk_level": risk_level,
        "ltv_analysis": ltv,
        "collateral_items": scored,
        "findings": findings,
    }
