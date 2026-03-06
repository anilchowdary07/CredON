"""
sector_analysis.py – Sector-level risk and macro-economic analysis.

Combines static sector benchmarks with live web research to assess
the macro-environment in which the borrower operates.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import config

logger = logging.getLogger(__name__)


# ── Sector Risk Profiles ──────────────────────────────────────────────────────
# Static risk profiles based on RBI sector classification data

SECTOR_RISK_PROFILES: Dict[str, Dict] = {
    "steel": {
        "cyclicality": "HIGH",
        "commodity_exposure": "HIGH",
        "regulatory_risk": "MEDIUM",
        "npa_rate_pct": 11.2,
        "capacity_overhang": True,
        "export_sensitivity": True,
        "key_risks": ["commodity price volatility", "Chinese overcapacity", "energy costs"],
    },
    "textile": {
        "cyclicality": "MEDIUM",
        "commodity_exposure": "MEDIUM",
        "regulatory_risk": "LOW",
        "npa_rate_pct": 7.3,
        "capacity_overhang": False,
        "export_sensitivity": True,
        "key_risks": ["cotton price volatility", "export competition", "labour costs"],
    },
    "pharma": {
        "cyclicality": "LOW",
        "commodity_exposure": "LOW",
        "regulatory_risk": "HIGH",
        "npa_rate_pct": 2.1,
        "capacity_overhang": False,
        "export_sensitivity": True,
        "key_risks": ["USFDA compliance", "API price volatility", "patent cliff"],
    },
    "real_estate": {
        "cyclicality": "HIGH",
        "commodity_exposure": "MEDIUM",
        "regulatory_risk": "HIGH",
        "npa_rate_pct": 14.5,
        "capacity_overhang": True,
        "export_sensitivity": False,
        "key_risks": ["interest rate sensitivity", "regulatory delays", "customer defaults"],
    },
    "it": {
        "cyclicality": "LOW",
        "commodity_exposure": "NONE",
        "regulatory_risk": "LOW",
        "npa_rate_pct": 0.9,
        "capacity_overhang": False,
        "export_sensitivity": True,
        "key_risks": ["attrition", "USD/INR forex", "global slowdown"],
    },
    "fmcg": {
        "cyclicality": "LOW",
        "commodity_exposure": "MEDIUM",
        "regulatory_risk": "LOW",
        "npa_rate_pct": 1.2,
        "capacity_overhang": False,
        "export_sensitivity": False,
        "key_risks": ["rural demand", "raw material costs", "private label competition"],
    },
    "infrastructure": {
        "cyclicality": "MEDIUM",
        "commodity_exposure": "HIGH",
        "regulatory_risk": "HIGH",
        "npa_rate_pct": 12.8,
        "capacity_overhang": False,
        "export_sensitivity": False,
        "key_risks": ["government policy", "land acquisition", "project delays"],
    },
    "auto": {
        "cyclicality": "HIGH",
        "commodity_exposure": "MEDIUM",
        "regulatory_risk": "MEDIUM",
        "npa_rate_pct": 4.3,
        "capacity_overhang": False,
        "export_sensitivity": True,
        "key_risks": ["EV disruption", "steel/aluminium costs", "fuel economy norms"],
    },
    "chemicals": {
        "cyclicality": "MEDIUM",
        "commodity_exposure": "HIGH",
        "regulatory_risk": "MEDIUM",
        "npa_rate_pct": 3.1,
        "capacity_overhang": False,
        "export_sensitivity": True,
        "key_risks": ["feedstock prices", "environment regulation", "China imports"],
    },
    "default": {
        "cyclicality": "MEDIUM",
        "commodity_exposure": "MEDIUM",
        "regulatory_risk": "MEDIUM",
        "npa_rate_pct": 5.0,
        "capacity_overhang": False,
        "export_sensitivity": False,
        "key_risks": ["sector-specific risks"],
    },
}

CYCLICALITY_SCORES = {"LOW": 80, "MEDIUM": 55, "HIGH": 30}
REGULATORY_SCORES = {"LOW": 85, "MEDIUM": 60, "HIGH": 35}
COMMODITY_SCORES = {"NONE": 95, "LOW": 80, "MEDIUM": 55, "HIGH": 30}


def get_sector_profile(sector: str) -> Dict[str, Any]:
    """Return the risk profile for a given sector (case-insensitive)."""
    sector_lower = sector.lower().strip()
    for key in SECTOR_RISK_PROFILES:
        if key in sector_lower or sector_lower in key:
            return {**SECTOR_RISK_PROFILES[key], "sector": key}
    return {**SECTOR_RISK_PROFILES["default"], "sector": "default"}


def compute_sector_risk_score(sector: str, benchmarks: Dict = None) -> Dict[str, Any]:
    """
    Compute a composite sector risk score (0-100, higher = better).

    Args:
        sector: sector name (e.g. "steel", "pharma")
        benchmarks: optional override for benchmark values
    """
    profile = get_sector_profile(sector)
    bm = benchmarks or config.SECTOR_BENCHMARKS.get(
        profile["sector"], config.SECTOR_BENCHMARKS["default"]
    )

    cyclicality_score = CYCLICALITY_SCORES.get(profile["cyclicality"], 55)
    regulatory_score = REGULATORY_SCORES.get(profile["regulatory_risk"], 60)
    commodity_score = COMMODITY_SCORES.get(profile["commodity_exposure"], 55)

    # NPA rate score (lower NPA = better)
    npa_rate = profile["npa_rate_pct"]
    npa_score = max(0, 100 - npa_rate * 5)

    # Growth score from benchmarks
    growth = bm.get("growth", 5.0)
    growth_score = min(100, growth * 6)   # Scale: 15% growth → 90 score

    composite = (
        cyclicality_score * 0.25 +
        regulatory_score  * 0.20 +
        commodity_score   * 0.20 +
        npa_score         * 0.20 +
        growth_score      * 0.15
    )

    risk_level = (
        "LOW" if composite >= 70
        else "MEDIUM" if composite >= 50
        else "HIGH"
    )

    return {
        "sector": sector,
        "profile": profile,
        "benchmarks": bm,
        "component_scores": {
            "cyclicality": cyclicality_score,
            "regulatory":  regulatory_score,
            "commodity":   commodity_score,
            "npa_rate":    round(npa_score, 1),
            "growth":      round(growth_score, 1),
        },
        "sector_score": round(composite, 1),
        "risk_level": risk_level,
        "key_risks": profile.get("key_risks", []),
    }


def compare_company_to_sector(
    company_financials: Dict[str, Any],
    sector: str,
) -> Dict[str, Any]:
    """
    Benchmark a company's key metrics against sector averages.

    Returns deviation flags for metrics that are worse than sector avg.
    """
    bm = config.SECTOR_BENCHMARKS.get(
        sector.lower(), config.SECTOR_BENCHMARKS["default"]
    )
    comparisons = []

    # Net margin comparison
    company_margin = company_financials.get("net_margin_pct")
    if company_margin is not None:
        sector_margin = bm.get("avg_margin", 8.0)
        deviation = company_margin - sector_margin
        comparisons.append({
            "metric": "net_margin_pct",
            "company_value": round(company_margin, 2),
            "sector_avg": sector_margin,
            "deviation": round(deviation, 2),
            "status": "ABOVE_AVERAGE" if deviation >= 0 else "BELOW_AVERAGE",
        })

    # DE ratio comparison
    company_de = company_financials.get("de_ratio")
    if company_de is not None:
        sector_de = bm.get("avg_de", 1.5)
        deviation = company_de - sector_de  # Higher DE = worse
        comparisons.append({
            "metric": "de_ratio",
            "company_value": round(company_de, 2),
            "sector_avg": sector_de,
            "deviation": round(deviation, 2),
            "status": "BETTER_THAN_SECTOR" if company_de <= sector_de else "WORSE_THAN_SECTOR",
        })

    below_avg = [c for c in comparisons if c.get("status") in ("BELOW_AVERAGE", "WORSE_THAN_SECTOR")]

    return {
        "sector": sector,
        "comparisons": comparisons,
        "below_sector_average": below_avg,
        "sector_alignment": (
            "STRONG" if len(below_avg) == 0
            else "MODERATE" if len(below_avg) <= 1
            else "WEAK"
        ),
    }
