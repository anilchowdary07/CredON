"""
ratio_calculator.py – Standard financial ratio computation.

All ratios follow Indian banking / RBI guidelines.
Input: a dict containing balance sheet and P&L line items.
Output: a flat dict of computed ratios with qualitative grades.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, Optional

import numpy as np

logger = logging.getLogger(__name__)


# ── Grade thresholds ──────────────────────────────────────────────────────────

def _grade(value: float, good_min: float, ok_min: float, reverse: bool = False) -> str:
    """Classify a ratio as GOOD / ACCEPTABLE / POOR."""
    if reverse:                         # Lower = better (e.g. DE ratio)
        if value <= good_min:
            return "GOOD"
        elif value <= ok_min:
            return "ACCEPTABLE"
        else:
            return "POOR"
    else:
        if value >= good_min:
            return "GOOD"
        elif value >= ok_min:
            return "ACCEPTABLE"
        else:
            return "POOR"


def safe_div(numerator: Optional[float], denominator: Optional[float],
             default: float = 0.0) -> float:
    """Safe division returning default on None or div-by-zero."""
    if numerator is None or denominator is None:
        return default
    if denominator == 0:
        return default
    return float(numerator) / float(denominator)


# ── Liquidity Ratios ──────────────────────────────────────────────────────────

def current_ratio(current_assets: float, current_liabilities: float) -> Dict:
    val = safe_div(current_assets, current_liabilities)
    return {
        "value": round(val, 2),
        "grade": _grade(val, 1.5, 1.0),
        "interpretation": (
            "Strong short-term liquidity" if val >= 1.5
            else "Adequate liquidity" if val >= 1.0
            else "Liquidity stress – current liabilities exceed assets"
        ),
    }


def quick_ratio(current_assets: float, inventory: float,
                current_liabilities: float) -> Dict:
    val = safe_div(current_assets - inventory, current_liabilities)
    return {
        "value": round(val, 2),
        "grade": _grade(val, 1.0, 0.7),
        "interpretation": (
            "Excellent quick liquidity" if val >= 1.0
            else "Moderate quick liquidity" if val >= 0.7
            else "Immediate liquidity concern"
        ),
    }


def cash_ratio(cash: float, current_liabilities: float) -> Dict:
    val = safe_div(cash, current_liabilities)
    return {
        "value": round(val, 2),
        "grade": _grade(val, 0.5, 0.2),
        "interpretation": (
            "High cash buffer" if val >= 0.5
            else "Adequate cash reserves" if val >= 0.2
            else "Low cash reserves"
        ),
    }


# ── Leverage / Solvency Ratios ────────────────────────────────────────────────

def debt_to_equity(total_debt: float, equity: float) -> Dict:
    val = safe_div(total_debt, equity)
    return {
        "value": round(val, 2),
        "grade": _grade(val, 1.0, 2.0, reverse=True),
        "interpretation": (
            "Conservative leverage" if val <= 1.0
            else "Moderate leverage – monitor closely" if val <= 2.0
            else "High leverage – significant financial risk"
        ),
    }


def debt_ratio(total_debt: float, total_assets: float) -> Dict:
    val = safe_div(total_debt, total_assets)
    return {
        "value": round(val, 2),
        "grade": _grade(val, 0.4, 0.6, reverse=True),
        "interpretation": (
            "Asset-rich balance sheet" if val <= 0.4
            else "Moderate debt load" if val <= 0.6
            else "Asset base heavily encumbered by debt"
        ),
    }


def interest_coverage(ebit: float, interest_expense: float) -> Dict:
    val = safe_div(ebit, interest_expense)
    return {
        "value": round(val, 2),
        "grade": _grade(val, 3.0, 1.5),
        "interpretation": (
            "Comfortably covers interest obligations" if val >= 3.0
            else "Barely covers interest – elevated risk" if val >= 1.5
            else "Unable to comfortably service interest from operations"
        ),
    }


def net_debt_to_ebitda(net_debt: float, ebitda: float) -> Dict:
    val = safe_div(net_debt, ebitda)
    return {
        "value": round(val, 2),
        "grade": _grade(val, 2.0, 4.0, reverse=True),
        "interpretation": (
            "Manageable debt burden" if val <= 2.0
            else "Elevated but manageable" if val <= 4.0
            else "Excessive leverage relative to earnings"
        ),
    }


# ── Profitability Ratios ──────────────────────────────────────────────────────

def net_profit_margin(net_profit: float, revenue: float) -> Dict:
    val = safe_div(net_profit, revenue) * 100
    return {
        "value": round(val, 2),
        "grade": _grade(val, 10.0, 5.0),
        "interpretation": (
            "Healthy profitability" if val >= 10.0
            else "Moderate profitability" if val >= 5.0
            else "Thin or negative margins – concern"
        ),
    }


def operating_margin(ebit: float, revenue: float) -> Dict:
    val = safe_div(ebit, revenue) * 100
    return {
        "value": round(val, 2),
        "grade": _grade(val, 12.0, 6.0),
        "interpretation": (
            "Strong operating efficiency" if val >= 12.0
            else "Acceptable operating margins" if val >= 6.0
            else "Weak operating performance"
        ),
    }


def ebitda_margin(ebitda: float, revenue: float) -> Dict:
    val = safe_div(ebitda, revenue) * 100
    return {
        "value": round(val, 2),
        "grade": _grade(val, 15.0, 8.0),
        "interpretation": (
            "Robust EBITDA generation" if val >= 15.0
            else "Adequate EBITDA" if val >= 8.0
            else "Low EBITDA margin – operational efficiency improvement needed"
        ),
    }


def return_on_equity(net_profit: float, equity: float) -> Dict:
    val = safe_div(net_profit, equity) * 100
    return {
        "value": round(val, 2),
        "grade": _grade(val, 15.0, 8.0),
        "interpretation": (
            "Excellent shareholder returns" if val >= 15.0
            else "Moderate returns to equity" if val >= 8.0
            else "Poor returns on shareholders' capital"
        ),
    }


def return_on_assets(net_profit: float, total_assets: float) -> Dict:
    val = safe_div(net_profit, total_assets) * 100
    return {
        "value": round(val, 2),
        "grade": _grade(val, 8.0, 4.0),
        "interpretation": (
            "Efficient asset utilisation" if val >= 8.0
            else "Moderate asset utilisation" if val >= 4.0
            else "Poor asset productivity"
        ),
    }


# ── Efficiency Ratios ─────────────────────────────────────────────────────────

def asset_turnover(revenue: float, total_assets: float) -> Dict:
    val = safe_div(revenue, total_assets)
    return {
        "value": round(val, 2),
        "grade": _grade(val, 1.0, 0.5),
        "interpretation": (
            "High asset efficiency" if val >= 1.0
            else "Moderate asset efficiency" if val >= 0.5
            else "Poor asset turnover – potential overcapitalisation"
        ),
    }


def inventory_turnover(cogs: float, avg_inventory: float) -> Dict:
    val = safe_div(cogs, avg_inventory)
    return {
        "value": round(val, 2),
        "grade": _grade(val, 6.0, 3.0),
        "interpretation": (
            "Fast-moving inventory" if val >= 6.0
            else "Normal inventory velocity" if val >= 3.0
            else "Slow-moving inventory – working capital pressure"
        ),
    }


def receivables_turnover(revenue: float, avg_receivables: float) -> Dict:
    val = safe_div(revenue, avg_receivables)
    return {
        "value": round(val, 2),
        "grade": _grade(val, 8.0, 4.0),
        "interpretation": (
            "Efficient collections" if val >= 8.0
            else "Acceptable collection period" if val >= 4.0
            else "Slow receivables – credit risk in customer base"
        ),
    }


# ── Composite Score ───────────────────────────────────────────────────────────

def compute_all_ratios(financials: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compute all applicable ratios from a flat financials dict.

    Expected keys (all optional, missing values produce None):
    current_assets, current_liabilities, inventory, cash,
    total_debt, equity, total_assets, revenue, net_profit,
    ebit, ebitda, interest_expense, depreciation,
    net_debt, cogs, avg_inventory, avg_receivables
    """
    f = financials
    ratios = {}

    ca   = f.get("current_assets")
    cl   = f.get("current_liabilities")
    inv  = f.get("inventory", 0.0) or 0.0
    cash = f.get("cash")
    debt = f.get("total_debt")
    eq   = f.get("equity")
    ta   = f.get("total_assets")
    rev  = f.get("revenue")
    np_  = f.get("net_profit")
    ebit = f.get("ebit")
    ebitda = f.get("ebitda")
    int_exp = f.get("interest_expense")
    net_debt = debt - (cash or 0) if debt else None
    cogs = f.get("cogs")
    avg_inv = f.get("avg_inventory", inv)
    avg_rec = f.get("avg_receivables")

    if ca and cl:
        ratios["current_ratio"] = current_ratio(ca, cl)
    if ca and cl:
        ratios["quick_ratio"] = quick_ratio(ca, inv, cl)
    if cash and cl:
        ratios["cash_ratio"] = cash_ratio(cash, cl)
    if debt and eq:
        ratios["debt_to_equity"] = debt_to_equity(debt, eq)
    if debt and ta:
        ratios["debt_ratio"] = debt_ratio(debt, ta)
    if ebit and int_exp:
        ratios["interest_coverage"] = interest_coverage(ebit, int_exp)
    if net_debt and ebitda:
        ratios["net_debt_to_ebitda"] = net_debt_to_ebitda(net_debt, ebitda)
    if np_ is not None and rev:
        ratios["net_profit_margin"] = net_profit_margin(np_, rev)
    if ebit and rev:
        ratios["operating_margin"] = operating_margin(ebit, rev)
    if ebitda and rev:
        ratios["ebitda_margin"] = ebitda_margin(ebitda, rev)
    if np_ is not None and eq:
        ratios["return_on_equity"] = return_on_equity(np_, eq)
    if np_ is not None and ta:
        ratios["return_on_assets"] = return_on_assets(np_, ta)
    if rev and ta:
        ratios["asset_turnover"] = asset_turnover(rev, ta)
    if cogs and avg_inv:
        ratios["inventory_turnover"] = inventory_turnover(cogs, avg_inv)
    if rev and avg_rec:
        ratios["receivables_turnover"] = receivables_turnover(rev, avg_rec)

    # Compute a simplified financial health score (0-100)
    grade_scores = {"GOOD": 100, "ACCEPTABLE": 60, "POOR": 20}
    grade_list = [r["grade"] for r in ratios.values() if "grade" in r]
    health_score = (
        sum(grade_scores[g] for g in grade_list) / len(grade_list)
        if grade_list else 50.0
    )

    return {
        "ratios": ratios,
        "health_score": round(health_score, 1),
        "total_ratios_computed": len(ratios),
        "poor_ratios": [k for k, v in ratios.items() if v.get("grade") == "POOR"],
        "good_ratios": [k for k, v in ratios.items() if v.get("grade") == "GOOD"],
    }
