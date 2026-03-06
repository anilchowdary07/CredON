"""
cashflow_analysis.py – Cash flow quality and repayment capacity analysis.

Key metrics: DSCR, Free Cash Flow, Cash Flow Stability, Operating Cash Flow ratio.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def safe_div(num: Optional[float], den: Optional[float], default: float = 0.0) -> float:
    if num is None or den is None or den == 0:
        return default
    return float(num) / float(den)


# ── DSCR (Debt Service Coverage Ratio) ───────────────────────────────────────

def compute_dscr(net_cash_from_operations: float,
                 annual_debt_service: float) -> Dict:
    """
    DSCR = Net Cash from Operations / Annual Debt Service
    Debt service = Principal repayment + Interest payments.
    """
    dscr = safe_div(net_cash_from_operations, annual_debt_service, default=0.0)
    if dscr >= 1.5:
        grade = "STRONG"
        comment = "Comfortable debt service coverage – repayment risk is low."
    elif dscr >= 1.25:
        grade = "ADEQUATE"
        comment = "Meets minimum DSCR benchmark – monitor for cash flow dips."
    elif dscr >= 1.0:
        grade = "WEAK"
        comment = "Borderline coverage – any revenue decline may impair repayment."
    else:
        grade = "CRITICAL"
        comment = "Insufficient cash flows to service debt obligations."

    return {
        "dscr": round(dscr, 2),
        "grade": grade,
        "comment": comment,
        "meets_bank_benchmark": dscr >= 1.25,
    }


# ── Free Cash Flow ────────────────────────────────────────────────────────────

def compute_free_cash_flow(operating_cash_flow: float,
                           capital_expenditure: float) -> Dict:
    """FCF = Operating Cash Flow – Capital Expenditure."""
    fcf = operating_cash_flow - capital_expenditure
    return {
        "free_cash_flow": round(fcf, 2),
        "is_positive": fcf > 0,
        "comment": (
            "Positive FCF – company generates cash after capex."
            if fcf > 0
            else "Negative FCF – company is investing more than it earns operationally."
        ),
    }


# ── Cash Flow Stability ───────────────────────────────────────────────────────

def compute_cash_flow_stability(monthly_cash_flows: List[float]) -> Dict:
    """
    Measure consistency of cash flows over time.
    Returns coefficient of variation (CV) and stability score (0-100).
    """
    if not monthly_cash_flows or len(monthly_cash_flows) < 2:
        return {"stability_score": 50.0, "cv": None, "comment": "Insufficient data"}

    arr = np.array(monthly_cash_flows, dtype=float)
    mean = arr.mean()
    std = arr.std()

    if mean == 0:
        cv = float("inf")
    else:
        cv = std / abs(mean)

    # Convert CV to a 0-100 stability score (lower CV = higher stability)
    if cv <= 0.1:
        stability_score = 95.0
    elif cv <= 0.25:
        stability_score = 80.0
    elif cv <= 0.5:
        stability_score = 60.0
    elif cv <= 1.0:
        stability_score = 40.0
    else:
        stability_score = 20.0

    return {
        "stability_score": round(stability_score, 1),
        "cv": round(cv, 3) if cv != float("inf") else None,
        "mean_cash_flow": round(float(mean), 2),
        "std_cash_flow": round(float(std), 2),
        "comment": (
            "Very consistent cash flows" if stability_score >= 80
            else "Moderately consistent cash flows" if stability_score >= 60
            else "Volatile cash flows – repayment reliability concern"
        ),
    }


# ── Bank Balance Volatility ───────────────────────────────────────────────────

def compute_balance_volatility(balances: List[float]) -> Dict:
    """Analyse average and volatility of bank balances."""
    if not balances:
        return {"avg_balance": 0, "volatility_score": 50}

    arr = np.array(balances, dtype=float)
    avg = float(arr.mean())
    std = float(arr.std())
    min_bal = float(arr.min())
    max_bal = float(arr.max())

    cv = std / abs(avg) if avg != 0 else float("inf")
    volatility_score = max(0, 100 - min(cv * 100, 100))

    return {
        "avg_balance": round(avg, 2),
        "min_balance": round(min_bal, 2),
        "max_balance": round(max_bal, 2),
        "std_balance": round(std, 2),
        "cv": round(cv, 3) if cv != float("inf") else None,
        "volatility_score": round(volatility_score, 1),
        "low_balance_flag": min_bal < 0,
        "comment": (
            "Stable bank balances" if volatility_score >= 70
            else "Fluctuating balances – liquidity management concern"
        ),
    }


# ── Operating Cash Flow Ratio ─────────────────────────────────────────────────

def compute_ocf_ratio(operating_cash_flow: float,
                      current_liabilities: float) -> Dict:
    """OCF Ratio = Operating Cash Flow / Current Liabilities."""
    val = safe_div(operating_cash_flow, current_liabilities)
    return {
        "ocf_ratio": round(val, 2),
        "grade": "GOOD" if val >= 0.4 else "ADEQUATE" if val >= 0.2 else "POOR",
        "comment": (
            "Strong operating cash flow relative to short-term obligations"
            if val >= 0.4
            else "Moderate OCF ratio" if val >= 0.2
            else "Weak OCF ratio – difficulty meeting current liabilities from operations"
        ),
    }


# ── Revenue Trend ─────────────────────────────────────────────────────────────

def compute_revenue_trend(revenues: List[float]) -> Dict:
    """
    Calculate CAGR and trend direction from a list of annual revenues.
    `revenues` should be sorted oldest to newest.
    """
    if not revenues or len(revenues) < 2:
        return {"cagr": None, "trend": "INSUFFICIENT_DATA", "yoy_growth_rates": []}

    revenues = [r for r in revenues if r and r > 0]
    if len(revenues) < 2:
        return {"cagr": None, "trend": "INSUFFICIENT_DATA", "yoy_growth_rates": []}

    yoy = [
        round((revenues[i] - revenues[i - 1]) / revenues[i - 1] * 100, 1)
        for i in range(1, len(revenues))
    ]
    n = len(revenues) - 1
    cagr = (revenues[-1] / revenues[0]) ** (1 / n) - 1

    if cagr > 0.10:
        trend = "GROWING"
    elif cagr > 0.0:
        trend = "STABLE"
    else:
        trend = "DECLINING"

    return {
        "cagr": round(cagr * 100, 2),
        "trend": trend,
        "yoy_growth_rates": yoy,
        "latest_revenue": revenues[-1],
    }


# ── Full Cash Flow Analysis ───────────────────────────────────────────────────

def analyse_cash_flows(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Run all cash flow analyses from a single input dict.

    Expected keys (all optional):
    operating_cash_flow, capital_expenditure, annual_debt_service,
    monthly_cash_flows (list), bank_balances (list), current_liabilities,
    revenues (list – annual, oldest first)
    """
    results: Dict[str, Any] = {}

    ocf = data.get("operating_cash_flow")
    capex = data.get("capital_expenditure", 0.0) or 0.0
    debt_service = data.get("annual_debt_service")
    monthly_cfs = data.get("monthly_cash_flows", [])
    balances = data.get("bank_balances", [])
    cl = data.get("current_liabilities")
    revenues = data.get("revenues", [])

    if ocf and debt_service:
        results["dscr"] = compute_dscr(ocf, debt_service)

    if ocf:
        results["free_cash_flow"] = compute_free_cash_flow(ocf, capex)

    if monthly_cfs:
        results["stability"] = compute_cash_flow_stability(monthly_cfs)

    if balances:
        results["balance_volatility"] = compute_balance_volatility(balances)

    if ocf and cl:
        results["ocf_ratio"] = compute_ocf_ratio(ocf, cl)

    if revenues:
        results["revenue_trend"] = compute_revenue_trend(revenues)

    # Composite cash flow score (0-100)
    score_components = []
    if "dscr" in results:
        dscr_val = results["dscr"]["dscr"]
        dscr_score = min(100, dscr_val / 2.0 * 100)
        score_components.append(dscr_score)

    if "stability" in results:
        score_components.append(results["stability"]["stability_score"])

    if "balance_volatility" in results:
        score_components.append(results["balance_volatility"]["volatility_score"])

    if "ocf_ratio" in results:
        ocf_r = results["ocf_ratio"]["ocf_ratio"]
        score_components.append(min(100, ocf_r / 0.4 * 100))

    cash_flow_score = (
        sum(score_components) / len(score_components) if score_components else 50.0
    )
    results["cash_flow_score"] = round(cash_flow_score, 1)

    # Repayment capacity flag
    dscr_ok = results.get("dscr", {}).get("meets_bank_benchmark", True)
    fcf_ok = results.get("free_cash_flow", {}).get("is_positive", True)
    results["repayment_capacity"] = (
        "STRONG" if (dscr_ok and fcf_ok and cash_flow_score >= 70)
        else "MODERATE" if (dscr_ok and cash_flow_score >= 45)
        else "WEAK"
    )

    return results
