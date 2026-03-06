"""
sector_risk_model.py – Sector-specific credit risk modelling.

Combines macro-economic indicators with sector NPA data to compute
adjusted risk weights for credit decisions.
"""
from __future__ import annotations

import logging
import math
from typing import Any, Dict, List, Optional

import config
from research.sector_analysis import get_sector_profile, compute_sector_risk_score

logger = logging.getLogger(__name__)


def get_sector_multiplier(sector: str) -> float:
    """
    Return a sector risk multiplier for interest rate pricing.
    Higher multiplier = higher risk = higher rate spread.
    Range: 0.8 (very safe) to 2.0 (high risk).
    """
    profile = get_sector_profile(sector)
    npa_rate = profile.get("npa_rate_pct", 5.0)
    cyclicality = profile.get("cyclicality", "MEDIUM")

    base = 1.0
    # NPA adjustment
    if npa_rate > 10:
        base += 0.5
    elif npa_rate > 5:
        base += 0.25

    # Cyclicality adjustment
    if cyclicality == "HIGH":
        base += 0.25
    elif cyclicality == "LOW":
        base -= 0.1

    return round(max(0.8, min(base, 2.0)), 2)


def compute_regulatory_exposure(sector: str, description: str = "") -> Dict[str, Any]:
    """
    Estimate sector-specific regulatory risk exposure.
    Factors in pending policy changes, licensing requirements etc.
    """
    profile = get_sector_profile(sector)
    regulatory_risk = profile.get("regulatory_risk", "MEDIUM")

    base_score = {"LOW": 80, "MEDIUM": 55, "HIGH": 30}.get(regulatory_risk, 55)

    # Check description for additional signals
    lower = description.lower()
    penalty = 0
    findings = []

    risk_keywords = [
        "regulatory action", "license cancelled", "penalty", "notice",
        "investigation", "scrutiny", "ban", "suspension"
    ]
    for kw in risk_keywords:
        if kw in lower:
            penalty += 10
            findings.append(f"Regulatory keyword detected: '{kw}'")

    adjusted_score = max(0, base_score - penalty)

    return {
        "sector": sector,
        "base_regulatory_risk": regulatory_risk,
        "regulatory_score": adjusted_score,
        "risk_level": (
            "HIGH" if adjusted_score < 40
            else "MEDIUM" if adjusted_score < 65
            else "LOW"
        ),
        "findings": findings,
    }


def assess_commodity_exposure(
    sector: str,
    key_inputs: List[str] = None,
) -> Dict[str, Any]:
    """
    Assess commodity price risk for a company in a given sector.
    """
    profile = get_sector_profile(sector)
    commodity_exposure = profile.get("commodity_exposure", "MEDIUM")

    score = {"NONE": 95, "LOW": 80, "MEDIUM": 55, "HIGH": 30}.get(commodity_exposure, 55)

    key_risk_inputs = profile.get("key_risks", [])
    commodity_risks = [r for r in key_risk_inputs if "price" in r or "commodity" in r or "cost" in r]

    return {
        "commodity_exposure_level": commodity_exposure,
        "score": score,
        "key_commodity_risks": commodity_risks,
        "hedging_recommended": commodity_exposure in ("HIGH", "MEDIUM"),
    }


def compute_full_sector_risk(
    sector: str,
    company_financials: Dict[str, Any] = None,
    additional_context: str = "",
) -> Dict[str, Any]:
    """
    Comprehensive sector risk assessment combining all sub-modules.

    Returns composite sector risk score and detailed breakdown.
    """
    sector_score = compute_sector_risk_score(sector)
    regulatory = compute_regulatory_exposure(sector, additional_context)
    commodity = assess_commodity_exposure(sector)
    multiplier = get_sector_multiplier(sector)

    composite = (
        sector_score["sector_score"] * 0.50 +
        regulatory["regulatory_score"] * 0.30 +
        commodity["score"] * 0.20
    )

    risk_flags = []
    if sector_score["risk_level"] == "HIGH":
        risk_flags.append(f"Sector '{sector}' is classified as high-risk by baseline model.")
    if regulatory["risk_level"] == "HIGH":
        risk_flags.append("Elevated regulatory risk in this sector.")
    if commodity["commodity_exposure_level"] == "HIGH":
        risk_flags.append("High commodity price sensitivity – consider hedging covenants.")

    return {
        "sector": sector,
        "composite_sector_score": round(composite, 1),
        "risk_level": (
            "HIGH" if composite < 45
            else "MEDIUM" if composite < 65
            else "LOW"
        ),
        "sector_multiplier": multiplier,
        "sector_risk_details": sector_score,
        "regulatory_risk": regulatory,
        "commodity_risk": commodity,
        "risk_flags": risk_flags,
    }
