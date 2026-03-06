"""
promoter_network.py – Promoter relationship network analysis.

Maps relationships between promoters, directors, group companies,
and related entities using NetworkX. Identifies risky shareholding
patterns and cross-guarantees.
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Set

logger = logging.getLogger(__name__)

try:
    import networkx as nx
    NX_AVAILABLE = True
except ImportError:
    NX_AVAILABLE = False
    logger.warning("NetworkX not installed – promoter network analysis limited")


def build_promoter_graph(
    entities: List[Dict[str, Any]],
) -> Optional["nx.Graph"]:
    """
    Build an undirected relationship graph.

    Each entity dict should have:
    {
      "name": str,
      "type": "promoter" | "company" | "director" | "guarantor",
      "connections": [list of names this entity is connected to]
    }
    """
    if not NX_AVAILABLE:
        return None
    G = nx.Graph()
    for entity in entities:
        name = entity.get("name", "")
        etype = entity.get("type", "unknown")
        G.add_node(name, entity_type=etype)
        for connected_to in entity.get("connections", []):
            G.add_edge(name, connected_to)
    return G


def analyse_promoter_concentration(
    shareholding: Dict[str, float],
) -> Dict[str, Any]:
    """
    Analyse promoter shareholding concentration.

    Args:
        shareholding: {"promoter_name": percentage_held, ...}

    High promoter concentration (>75%) is not inherently negative in India
    but reduces public float and governance oversight.
    """
    if not shareholding:
        return {"total_promoter_hold": None, "concentration_risk": "UNKNOWN"}

    total = sum(shareholding.values())
    top_promoter = max(shareholding, key=shareholding.get) if shareholding else None

    risk_level = (
        "HIGH" if total > 90
        else "MEDIUM" if total > 75
        else "LOW"
    )

    return {
        "total_promoter_hold": round(total, 2),
        "top_promoter": top_promoter,
        "top_promoter_hold": round(shareholding.get(top_promoter, 0), 2) if top_promoter else None,
        "promoter_count": len(shareholding),
        "concentration_risk": risk_level,
        "public_float_pct": round(100 - total, 2),
        "comment": (
            f"Promoters hold {total:.1f}% – "
            + (
                "very high concentration, limited public oversight."
                if total > 90
                else "moderate concentration." if total > 75
                else "healthy promoter-public balance."
            )
        ),
    }


def detect_cross_holdings(
    entities: List[Dict],
) -> Dict[str, Any]:
    """
    Detect circular cross-shareholding patterns that could indicate
    share price manipulation or fund diversion.
    """
    if not NX_AVAILABLE:
        return {"cycles": [], "risk": "UNKNOWN"}

    G = nx.DiGraph()
    for entity in entities:
        name = entity.get("name", "")
        for owns in entity.get("owns", []):
            G.add_edge(name, owns)

    cycles = list(nx.simple_cycles(G))

    return {
        "cycles": cycles[:10],
        "cycle_count": len(cycles),
        "risk": (
            "CRITICAL" if len(cycles) >= 3
            else "HIGH" if len(cycles) >= 1
            else "NONE"
        ),
        "comment": (
            f"Detected {len(cycles)} circular shareholding pattern(s)."
            if cycles
            else "No circular shareholding detected."
        ),
    }


def compute_promoter_risk_score(
    news_sentiment: str,      # "POSITIVE" | "CAUTIONARY" | "NEGATIVE" | "VERY_NEGATIVE"
    legal_cases: int,         # Count of legal cases against promoters
    director_changes: int,    # Recent director changes (past 2 years)
    shareholding_pct: float,  # Total promoter holding %
    cross_holdings: bool,     # Cross-holding detected
) -> Dict[str, Any]:
    """
    Compute a composite promoter risk score (0-100, higher = better).
    """
    # News sentiment score
    sentiment_scores = {
        "POSITIVE":      90,
        "NEUTRAL":       70,
        "CAUTIONARY":    50,
        "NEGATIVE":      25,
        "VERY_NEGATIVE": 5,
    }
    news_score = sentiment_scores.get(news_sentiment, 60)

    # Legal penalty
    legal_penalty = min(legal_cases * 15, 60)
    legal_score = max(0, 100 - legal_penalty)

    # Director changes penalty (>3 in 2 years is warning sign)
    director_score = max(0, 100 - max(0, director_changes - 1) * 20)

    # Cross-holding penalty
    cross_score = 30 if cross_holdings else 100

    # Shareholding – flag both extremes
    if shareholding_pct >= 90:
        holding_score = 50
    elif shareholding_pct >= 51:
        holding_score = 80
    else:
        holding_score = 60

    composite = (
        news_score    * 0.30 +
        legal_score   * 0.30 +
        director_score * 0.20 +
        cross_score   * 0.10 +
        holding_score * 0.10
    )

    risk_flags = []
    if legal_cases > 0:
        risk_flags.append(f"{legal_cases} legal case(s) against promoters")
    if director_changes > 3:
        risk_flags.append(f"{director_changes} director changes in past 2 years")
    if cross_holdings:
        risk_flags.append("Circular cross-shareholding detected")
    if news_sentiment in ("NEGATIVE", "VERY_NEGATIVE"):
        risk_flags.append(f"Adverse news sentiment: {news_sentiment}")

    return {
        "promoter_score": round(composite, 1),
        "risk_level": (
            "LOW" if composite >= 70
            else "MEDIUM" if composite >= 45
            else "HIGH"
        ),
        "component_scores": {
            "news_sentiment": news_score,
            "legal":          legal_score,
            "director_stability": director_score,
            "cross_holdings": cross_score,
            "shareholding":   holding_score,
        },
        "risk_flags": risk_flags,
    }
