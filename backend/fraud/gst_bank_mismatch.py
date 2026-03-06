"""
gst_bank_mismatch.py – Detect discrepancies between declared GST turnover
and actual bank credit receipts.

A large mismatch is a key indicator of revenue manipulation or tax evasion.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

# Threshold above which a mismatch is flagged
DEFAULT_MISMATCH_THRESHOLD_PCT = 20.0


def compute_gst_bank_mismatch(
    gst_turnover: float,
    bank_credits: float,
    period_label: str = "Annual",
    threshold_pct: float = DEFAULT_MISMATCH_THRESHOLD_PCT,
) -> Dict[str, Any]:
    """
    Compare GST-declared turnover with bank-credited amounts for the same period.

    Args:
        gst_turnover:  Total turnover declared in GST filings (₹)
        bank_credits:  Total credit entries in bank statements (₹)
                       (should approximate the company's receipts)
        period_label:  Label for reporting (e.g. "FY2024")
        threshold_pct: Alert threshold (default 20 %)

    Returns a structured risk dict.
    """
    if gst_turnover <= 0:
        return {
            "period": period_label,
            "gst_turnover": gst_turnover,
            "bank_credits": bank_credits,
            "mismatch_pct": None,
            "mismatch_direction": "N/A",
            "risk_flag": False,
            "risk_level": "LOW",
            "comment": "GST turnover data unavailable or zero.",
        }

    mismatch_abs = abs(bank_credits - gst_turnover)
    mismatch_pct = (mismatch_abs / gst_turnover) * 100

    if bank_credits > gst_turnover:
        direction = "BANK_HIGHER"
        comment = (
            f"Bank credits exceed GST turnover by {mismatch_pct:.1f}%. "
            "Possible under-declaration of GST or non-GST income streams."
        )
    else:
        direction = "GST_HIGHER"
        comment = (
            f"GST turnover exceeds bank credits by {mismatch_pct:.1f}%. "
            "Possible inflated GST declarations or cash-only transactions."
        )

    risk_flag = mismatch_pct > threshold_pct
    if mismatch_pct <= 10:
        risk_level = "LOW"
    elif mismatch_pct <= 20:
        risk_level = "MEDIUM"
    elif mismatch_pct <= 40:
        risk_level = "HIGH"
    else:
        risk_level = "CRITICAL"

    return {
        "period": period_label,
        "gst_turnover": round(gst_turnover, 2),
        "bank_credits": round(bank_credits, 2),
        "mismatch_abs": round(mismatch_abs, 2),
        "mismatch_pct": round(mismatch_pct, 2),
        "mismatch_direction": direction,
        "risk_flag": risk_flag,
        "risk_level": risk_level,
        "comment": comment,
    }


def analyse_multi_period_mismatch(
    gst_monthly: List[float],
    bank_monthly: List[float],
    threshold_pct: float = DEFAULT_MISMATCH_THRESHOLD_PCT,
) -> Dict[str, Any]:
    """
    Analyse GST vs bank mismatch across multiple periods (months/quarters).

    Args:
        gst_monthly:  List of GST turnover values per period
        bank_monthly: List of bank credit values per period (same length)

    Returns:
        Aggregated risk assessment including period-level breakdown.
    """
    if len(gst_monthly) != len(bank_monthly):
        return {"error": "GST and bank lists must have the same length."}

    periods = []
    for i, (gst, bank) in enumerate(zip(gst_monthly, bank_monthly)):
        result = compute_gst_bank_mismatch(gst, bank, f"Period-{i+1}", threshold_pct)
        periods.append(result)

    # Aggregate
    mismatches = [p["mismatch_pct"] for p in periods if p.get("mismatch_pct") is not None]
    avg_mismatch = float(np.mean(mismatches)) if mismatches else 0.0
    max_mismatch = float(np.max(mismatches)) if mismatches else 0.0
    flagged_periods = [p for p in periods if p.get("risk_flag")]

    # Overall risk
    if avg_mismatch <= 10:
        overall_risk = "LOW"
    elif avg_mismatch <= 20:
        overall_risk = "MEDIUM"
    elif avg_mismatch <= 40:
        overall_risk = "HIGH"
    else:
        overall_risk = "CRITICAL"

    # Fraud score contribution (0-100, higher = more suspicious)
    fraud_contribution = min(avg_mismatch * 2, 100)

    return {
        "period_count": len(gst_monthly),
        "flagged_periods": len(flagged_periods),
        "avg_mismatch_pct": round(avg_mismatch, 2),
        "max_mismatch_pct": round(max_mismatch, 2),
        "overall_risk": overall_risk,
        "fraud_contribution_score": round(fraud_contribution, 1),
        "period_breakdown": periods,
        "summary": (
            f"Average GST–Bank mismatch: {avg_mismatch:.1f}% over {len(gst_monthly)} periods. "
            f"{len(flagged_periods)} periods exceeded the {threshold_pct}% threshold."
        ),
    }


def detect_sudden_revenue_drop(revenues: List[float],
                                drop_threshold_pct: float = 30.0) -> Dict:
    """
    Flag sudden year-on-year or month-on-month revenue drops.
    Such drops can indicate fraud, account diversion, or business distress.
    """
    if len(revenues) < 2:
        return {"drops_detected": [], "summary": "Insufficient data"}

    drops = []
    for i in range(1, len(revenues)):
        if revenues[i - 1] > 0:
            change_pct = (revenues[i] - revenues[i - 1]) / revenues[i - 1] * 100
            if change_pct <= -drop_threshold_pct:
                drops.append({
                    "period_index": i,
                    "from_value": revenues[i - 1],
                    "to_value": revenues[i],
                    "drop_pct": round(abs(change_pct), 1),
                })

    return {
        "drops_detected": drops,
        "count": len(drops),
        "flag": len(drops) > 0,
        "summary": (
            f"Detected {len(drops)} sudden revenue drop(s) exceeding {drop_threshold_pct}%."
            if drops
            else "No sudden revenue drops detected."
        ),
    }
