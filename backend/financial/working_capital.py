"""
working_capital.py – Working Capital Cycle (Cash Conversion Cycle) analysis.

Computes DSO, DPO, DIO, NWC, and overall working capital efficiency score.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


def safe_div(n: Optional[float], d: Optional[float], default: float = 0.0) -> float:
    if n is None or d is None or d == 0:
        return default
    return float(n) / float(d)


# ── Days Sales Outstanding (Receivables Days) ─────────────────────────────────

def compute_dso(accounts_receivable: float, revenue: float,
                days: int = 365) -> Dict:
    """DSO = (Accounts Receivable / Revenue) × Days."""
    dso = safe_div(accounts_receivable, revenue) * days
    if dso <= 30:
        grade = "EXCELLENT"
    elif dso <= 60:
        grade = "GOOD"
    elif dso <= 90:
        grade = "ACCEPTABLE"
    else:
        grade = "POOR"

    return {
        "dso_days": round(dso, 1),
        "grade": grade,
        "comment": (
            f"Collecting receivables in ~{int(dso)} days. "
            + ("Efficient collections." if dso <= 60 else "Extended credit period – receivable risk.")
        ),
    }


# ── Days Payable Outstanding ──────────────────────────────────────────────────

def compute_dpo(accounts_payable: float, cogs: float, days: int = 365) -> Dict:
    """DPO = (Accounts Payable / COGS) × Days."""
    dpo = safe_div(accounts_payable, cogs) * days
    if dpo >= 45:
        grade = "GOOD"       # Company utilises supplier credit well
    elif dpo >= 30:
        grade = "ACCEPTABLE"
    else:
        grade = "POOR"       # Pays too quickly – misses working capital benefit

    return {
        "dpo_days": round(dpo, 1),
        "grade": grade,
        "comment": (
            f"Paying suppliers in ~{int(dpo)} days. "
            + ("Good use of trade credit." if dpo >= 45 else "Could stretch supplier payments further.")
        ),
    }


# ── Days Inventory Outstanding ────────────────────────────────────────────────

def compute_dio(inventory: float, cogs: float, days: int = 365) -> Dict:
    """DIO = (Inventory / COGS) × Days."""
    dio = safe_div(inventory, cogs) * days
    if dio <= 30:
        grade = "EXCELLENT"
    elif dio <= 60:
        grade = "GOOD"
    elif dio <= 90:
        grade = "ACCEPTABLE"
    else:
        grade = "POOR"

    return {
        "dio_days": round(dio, 1),
        "grade": grade,
        "comment": (
            f"Inventory held for ~{int(dio)} days. "
            + ("Fast-moving inventory." if dio <= 60 else "Slow-moving stock – potential write-off risk.")
        ),
    }


# ── Cash Conversion Cycle ─────────────────────────────────────────────────────

def compute_ccc(dso: float, dio: float, dpo: float) -> Dict:
    """CCC = DSO + DIO – DPO. Lower (even negative) is better."""
    ccc = dso + dio - dpo
    if ccc <= 30:
        grade = "EXCELLENT"
        comment = "Very efficient working capital cycle – minimal cash tied up."
    elif ccc <= 60:
        grade = "GOOD"
        comment = "Healthy cash conversion cycle."
    elif ccc <= 90:
        grade = "ACCEPTABLE"
        comment = "Moderate cycle – working capital management can be improved."
    else:
        grade = "POOR"
        comment = "Long cash conversion – significant working capital locked up."

    return {
        "ccc_days": round(ccc, 1),
        "grade": grade,
        "comment": comment,
    }


# ── Net Working Capital ───────────────────────────────────────────────────────

def compute_nwc(current_assets: float, current_liabilities: float) -> Dict:
    """NWC = Current Assets – Current Liabilities."""
    nwc = current_assets - current_liabilities
    nwc_ratio = safe_div(current_assets, current_liabilities)

    return {
        "net_working_capital": round(nwc, 2),
        "nwc_ratio": round(nwc_ratio, 2),
        "is_positive": nwc > 0,
        "comment": (
            f"Positive NWC of ₹{nwc:,.0f} – company can meet short-term obligations."
            if nwc > 0
            else f"Negative NWC of ₹{abs(nwc):,.0f} – current liabilities exceed current assets."
        ),
    }


# ── Working Capital Finance Requirement ──────────────────────────────────────

def compute_mpbf(nwc: float, current_assets: float,
                 method: int = 2) -> Dict:
    """
    Maximum Permissible Bank Finance (MPBF) – Tandon Committee norms.
    Method 2 (most common): MPBF = 0.75 × (CA) – NWC
    """
    if method == 2:
        mpbf = 0.75 * current_assets - nwc
    else:
        # Method 1: MPBF = 0.75 × (CA – CL)
        mpbf = 0.75 * nwc

    return {
        "mpbf": round(max(mpbf, 0), 2),
        "method": f"Tandon Method {method}",
        "comment": (
            f"Maximum bank finance permissible: ₹{max(mpbf,0):,.0f} "
            "(RBI Tandon Committee norms)."
        ),
    }


# ── Full Working Capital Analysis ─────────────────────────────────────────────

def analyse_working_capital(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Run complete working capital analysis.

    Expected keys (all optional):
    accounts_receivable, revenue, accounts_payable, cogs,
    inventory, current_assets, current_liabilities
    """
    ar   = data.get("accounts_receivable")
    rev  = data.get("revenue")
    ap   = data.get("accounts_payable")
    cogs = data.get("cogs")
    inv  = data.get("inventory", 0.0) or 0.0
    ca   = data.get("current_assets")
    cl   = data.get("current_liabilities")

    results: Dict[str, Any] = {}

    dso_val = dio_val = dpo_val = None

    if ar and rev:
        dso_result = compute_dso(ar, rev)
        results["dso"] = dso_result
        dso_val = dso_result["dso_days"]

    if ap and cogs:
        dpo_result = compute_dpo(ap, cogs)
        results["dpo"] = dpo_result
        dpo_val = dpo_result["dpo_days"]

    if cogs:
        dio_result = compute_dio(inv, cogs)
        results["dio"] = dio_result
        dio_val = dio_result["dio_days"]

    if dso_val is not None and dio_val is not None and dpo_val is not None:
        results["ccc"] = compute_ccc(dso_val, dio_val, dpo_val)

    if ca and cl:
        nwc_result = compute_nwc(ca, cl)
        results["nwc"] = nwc_result
        # MPBF
        results["mpbf"] = compute_mpbf(
            nwc_result["net_working_capital"], ca
        )

    # Working capital score (0-100)
    grade_scores = {"EXCELLENT": 100, "GOOD": 80, "ACCEPTABLE": 55, "POOR": 20}
    grades = []
    for key in ["dso", "dpo", "dio", "ccc"]:
        if key in results and "grade" in results[key]:
            grades.append(grade_scores.get(results[key]["grade"], 50))

    wc_score = sum(grades) / len(grades) if grades else 50.0

    results["working_capital_score"] = round(wc_score, 1)
    results["working_capital_efficiency"] = (
        "HIGH" if wc_score >= 75
        else "MODERATE" if wc_score >= 50
        else "LOW"
    )

    return results
