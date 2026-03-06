"""
customer_concentration.py – Customer and supplier concentration risk analysis.

High concentration in a single customer (>30%) or supplier is a key
business continuity and credit risk.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import numpy as np

logger = logging.getLogger(__name__)


def compute_herfindahl_index(shares: List[float]) -> float:
    """
    Herfindahl-Hirschman Index (HHI) – measure of concentration.
    HHI = sum of squared market share proportions.
    Range: 0 (perfectly distributed) to 1 (monopoly).
    """
    total = sum(shares)
    if total == 0:
        return 0.0
    proportions = [s / total for s in shares]
    return sum(p ** 2 for p in proportions)


def analyse_customer_concentration(
    customers: List[Dict[str, Any]],
    total_revenue: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Analyse revenue concentration across customers.

    Each customer dict:
    {
      "name": str,
      "revenue": float,   # Revenue from this customer
      "pct": float        # Optional: pre-computed percentage
    }
    """
    if not customers:
        return {
            "customer_count": 0,
            "concentration_risk": "UNKNOWN",
            "findings": ["No customer data provided."],
        }

    # Compute percentages
    revenues = [c.get("revenue", 0) or 0 for c in customers]
    total = total_revenue or sum(revenues)

    if total == 0:
        return {"error": "Total revenue is zero", "concentration_risk": "UNKNOWN"}

    enriched = []
    for c, rev in zip(customers, revenues):
        pct = c.get("pct") or (rev / total * 100)
        enriched.append({
            "name": c.get("name", "Unknown"),
            "revenue": round(rev, 2),
            "pct": round(pct, 1),
        })

    enriched.sort(key=lambda x: x["pct"], reverse=True)

    top1_pct = enriched[0]["pct"] if enriched else 0
    top3_pct = sum(c["pct"] for c in enriched[:3])
    top5_pct = sum(c["pct"] for c in enriched[:5])
    hhi = compute_herfindahl_index(revenues)

    findings = []
    risk_flags = []

    if top1_pct >= 50:
        findings.append(
            f"Top customer '{enriched[0]['name']}' contributes {top1_pct:.1f}% of revenue – "
            "extreme single-customer dependency."
        )
        risk_flags.append("critical_customer_concentration")
    elif top1_pct >= 30:
        findings.append(
            f"Top customer accounts for {top1_pct:.1f}% of revenue – elevated concentration."
        )
        risk_flags.append("high_customer_concentration")

    if top3_pct >= 80:
        findings.append(f"Top 3 customers represent {top3_pct:.1f}% of revenue – very thin diversification.")
        risk_flags.append("top3_concentration")

    # HHI interpretation
    if hhi > 0.5:
        hhi_risk = "HIGH"
        findings.append("Highly concentrated customer base (HHI > 0.5).")
    elif hhi > 0.25:
        hhi_risk = "MEDIUM"
    else:
        hhi_risk = "LOW"
        findings.append("Well-diversified customer base.")

    # Concentration score (0-100, higher = better diversification)
    top1_penalty = min(top1_pct * 1.2, 60)
    hhi_penalty = min(hhi * 30, 30)
    score = max(0, 100 - top1_penalty - hhi_penalty)

    return {
        "customer_count": len(customers),
        "top_customer": enriched[0] if enriched else None,
        "top1_pct": top1_pct,
        "top3_pct": round(top3_pct, 1),
        "top5_pct": round(top5_pct, 1),
        "hhi": round(hhi, 3),
        "hhi_risk": hhi_risk,
        "diversification_score": round(score, 1),
        "risk_level": (
            "HIGH" if score < 40
            else "MEDIUM" if score < 65
            else "LOW"
        ),
        "risk_flags": risk_flags,
        "findings": findings,
        "customer_breakdown": enriched[:10],
    }


def analyse_supplier_concentration(
    suppliers: List[Dict[str, Any]],
    total_purchases: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Analyse purchase/input concentration across suppliers.
    Same structure as customer concentration but for the supply side.
    """
    if not suppliers:
        return {
            "supplier_count": 0,
            "concentration_risk": "UNKNOWN",
            "findings": ["No supplier data provided."],
        }

    purchases = [s.get("purchases", s.get("amount", 0)) or 0 for s in suppliers]
    total = total_purchases or sum(purchases)

    if total == 0:
        return {"error": "Total purchases is zero"}

    enriched = []
    for s, pur in zip(suppliers, purchases):
        pct = pur / total * 100
        enriched.append({
            "name": s.get("name", "Unknown"),
            "purchases": round(pur, 2),
            "pct": round(pct, 1),
        })

    enriched.sort(key=lambda x: x["pct"], reverse=True)

    top1_pct = enriched[0]["pct"] if enriched else 0
    hhi = compute_herfindahl_index(purchases)

    findings = []
    risk_flags = []

    if top1_pct >= 50:
        findings.append(
            f"Single supplier '{enriched[0]['name']}' supplies {top1_pct:.1f}% of inputs – "
            "critical supply chain vulnerability."
        )
        risk_flags.append("single_supplier_dependency")
    elif top1_pct >= 30:
        findings.append(f"Top supplier accounts for {top1_pct:.1f}% – moderate dependency.")
        risk_flags.append("supplier_concentration")

    supplier_score = max(0, 100 - min(top1_pct * 1.2, 60) - min(hhi * 30, 30))

    return {
        "supplier_count": len(suppliers),
        "top_supplier": enriched[0] if enriched else None,
        "top1_pct": top1_pct,
        "hhi": round(hhi, 3),
        "diversification_score": round(supplier_score, 1),
        "risk_level": "HIGH" if supplier_score < 40 else "MEDIUM" if supplier_score < 65 else "LOW",
        "risk_flags": risk_flags,
        "findings": findings,
        "supplier_breakdown": enriched[:10],
    }
