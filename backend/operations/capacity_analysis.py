"""
capacity_analysis.py – Operational capacity utilisation and efficiency analysis.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


def compute_capacity_utilisation(
    actual_output: float,
    installed_capacity: float,
) -> Dict[str, Any]:
    """
    Capacity Utilisation = (Actual Output / Installed Capacity) × 100

    Optimal range for Indian manufacturing: 70-85%
    """
    if installed_capacity <= 0:
        return {"error": "Installed capacity must be positive", "utilisation_pct": None}

    util_pct = actual_output / installed_capacity * 100

    if util_pct >= 85:
        grade = "OPTIMAL"
        comment = "Near-full capacity – potential bottleneck risk; capex may be needed."
    elif util_pct >= 70:
        grade = "HEALTHY"
        comment = "Healthy utilisation – room for growth without significant capex."
    elif util_pct >= 50:
        grade = "MODERATE"
        comment = "Under-utilised capacity – fixed cost absorption is a concern."
    else:
        grade = "LOW"
        comment = "Severely under-utilised – high fixed cost burden per unit; revenue risk."

    return {
        "actual_output": actual_output,
        "installed_capacity": installed_capacity,
        "utilisation_pct": round(util_pct, 1),
        "grade": grade,
        "comment": comment,
    }


def compute_asset_efficiency(
    revenue: float,
    gross_fixed_assets: float,
    net_fixed_assets: float,
) -> Dict[str, Any]:
    """
    Asset Efficiency Ratios:
    - Fixed Asset Turnover = Revenue / Net Fixed Assets
    - Gross Asset Turnover = Revenue / Gross Fixed Assets
    """
    fat = revenue / net_fixed_assets if net_fixed_assets > 0 else 0.0
    gat = revenue / gross_fixed_assets if gross_fixed_assets > 0 else 0.0
    depreciation_absorbed = 1 - (net_fixed_assets / gross_fixed_assets) if gross_fixed_assets > 0 else 0.0

    return {
        "fixed_asset_turnover": round(fat, 2),
        "gross_asset_turnover": round(gat, 2),
        "depreciation_absorbed_pct": round(depreciation_absorbed * 100, 1),
        "grade": "GOOD" if fat >= 2.0 else "ACCEPTABLE" if fat >= 1.0 else "POOR",
        "comment": (
            f"Revenue generates {fat:.1f}x of net fixed assets annually. "
            + ("Efficient asset deployment." if fat >= 2.0 else "Low fixed asset productivity.")
        ),
    }


def assess_capacity_risk(
    utilisation_pct: Optional[float],
    asset_turnover: Optional[float],
    revenue_growth_pct: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Composite capacity risk assessment.
    """
    score = 70.0  # Default neutral score
    flags = []
    findings = []

    if utilisation_pct is not None:
        if utilisation_pct < 50:
            score -= 25
            flags.append("critically_low_utilisation")
            findings.append(f"Capacity utilisation at {utilisation_pct:.1f}% – very low.")
        elif utilisation_pct < 70:
            score -= 10
            findings.append(f"Below-optimal utilisation at {utilisation_pct:.1f}%.")

    if asset_turnover is not None:
        if asset_turnover < 0.5:
            score -= 20
            flags.append("poor_asset_efficiency")
            findings.append(f"Asset turnover of {asset_turnover:.2f}x – poor asset productivity.")

    if revenue_growth_pct is not None:
        if revenue_growth_pct < 0:
            score -= 15
            findings.append(f"Revenue declining at {revenue_growth_pct:.1f}% – worsening absorption.")
        elif revenue_growth_pct > 10:
            score += 10
            findings.append(f"Revenue growing at {revenue_growth_pct:.1f}% – positive capacity absorption.")

    score = max(0, min(score, 100))

    return {
        "capacity_risk_score": round(score, 1),
        "risk_level": "HIGH" if score < 40 else "MEDIUM" if score < 65 else "LOW",
        "risk_flags": flags,
        "findings": findings,
    }
