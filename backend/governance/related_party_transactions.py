"""
related_party_transactions.py – Related Party Transaction (RPT) risk analysis.

RPTs are a common channel for fund diversion in Indian corporate frauds.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import numpy as np

logger = logging.getLogger(__name__)


def analyse_rpt_transactions(
    transactions: List[Dict[str, Any]],
    total_revenue: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Analyse related-party transactions for risk signals.

    Each transaction dict should have:
    {
      "counterparty": str,
      "relationship": "subsidiary" | "associate" | "key_mgmt" | "promoter_entity" | "other",
      "type": "loan" | "sale" | "purchase" | "guarantee" | "rent" | "service",
      "amount": float,
      "terms": str | None   # "at arm's length" or notes
    }
    """
    if not transactions:
        return {
            "total_rpt_amount": 0.0,
            "rpt_count": 0,
            "risk_level": "LOW",
            "risk_flags": [],
            "findings": ["No related party transactions disclosed."],
        }

    total_rpt = sum(t.get("amount", 0) or 0 for t in transactions)
    rpt_count = len(transactions)

    # Breakdown by type
    type_totals: Dict[str, float] = {}
    for t in transactions:
        ttype = t.get("type", "other")
        type_totals[ttype] = type_totals.get(ttype, 0) + (t.get("amount", 0) or 0)

    # Flag specific high-risk types
    risk_flags = []
    loan_rpts = [t for t in transactions if t.get("type") == "loan"]
    guarantee_rpts = [t for t in transactions if t.get("type") == "guarantee"]
    promoter_rpts = [t for t in transactions if t.get("relationship") == "promoter_entity"]
    non_arms_length = [t for t in transactions if "not at arm" in str(t.get("terms", "")).lower()]

    findings = []

    if loan_rpts:
        loan_total = sum(t.get("amount", 0) for t in loan_rpts)
        findings.append(f"Inter-company loans: ₹{loan_total:,.0f} – scrutinise purpose and repayment terms.")
        risk_flags.append("intercompany_loans")

    if guarantee_rpts:
        guarantee_total = sum(t.get("amount", 0) for t in guarantee_rpts)
        findings.append(f"Related party guarantees: ₹{guarantee_total:,.0f}.")
        risk_flags.append("related_party_guarantees")

    if promoter_rpts:
        promo_total = sum(t.get("amount", 0) for t in promoter_rpts)
        findings.append(f"Transactions with promoter entities: ₹{promo_total:,.0f}.")
        risk_flags.append("promoter_entity_transactions")

    if non_arms_length:
        findings.append(f"{len(non_arms_length)} transaction(s) explicitly NOT at arm's length.")
        risk_flags.append("non_arms_length_transactions")

    # RPT as % of revenue
    rpt_revenue_pct = None
    if total_revenue and total_revenue > 0:
        rpt_revenue_pct = round(total_rpt / total_revenue * 100, 2)
        if rpt_revenue_pct > 20:
            findings.append(f"RPTs represent {rpt_revenue_pct:.1f}% of revenue – very high exposure.")
            risk_flags.append("high_rpt_revenue_ratio")
        elif rpt_revenue_pct > 10:
            findings.append(f"RPTs represent {rpt_revenue_pct:.1f}% of revenue – elevated exposure.")

    # Risk scoring
    base_penalty = 0
    base_penalty += len(loan_rpts) * 10
    base_penalty += len(guarantee_rpts) * 8
    base_penalty += len(promoter_rpts) * 12
    base_penalty += len(non_arms_length) * 20
    if rpt_revenue_pct and rpt_revenue_pct > 20:
        base_penalty += 20

    rpt_score = max(0, 100 - base_penalty)

    risk_level = (
        "HIGH" if rpt_score < 40
        else "MEDIUM" if rpt_score < 65
        else "LOW"
    )

    return {
        "total_rpt_amount": round(total_rpt, 2),
        "rpt_revenue_pct": rpt_revenue_pct,
        "rpt_count": rpt_count,
        "type_breakdown": {k: round(v, 2) for k, v in type_totals.items()},
        "rpt_score": rpt_score,
        "risk_level": risk_level,
        "risk_flags": risk_flags,
        "findings": findings,
    }
