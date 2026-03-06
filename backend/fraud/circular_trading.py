"""
circular_trading.py – Detect circular trading networks using graph analysis.

Circular trading (round-tripping) is a common fraud where companies create
artificial revenue by routing money through a network of related entities.

Algorithm:
1. Build a directed graph (nodes = GST entities, edges = transactions)
2. Detect cycles using NetworkX simple_cycles()
3. Score the risk based on cycle count, cycle length, and transaction volume
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Set, Tuple

import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

try:
    import networkx as nx
    NX_AVAILABLE = True
except ImportError:
    NX_AVAILABLE = False
    logger.error("NetworkX not installed – circular trading detection unavailable")


def build_transaction_graph(
    transactions: List[Dict[str, Any]],
    from_col: str = "from_entity",
    to_col: str = "to_entity",
    amount_col: str = "amount",
    entity_col: str = None,          # Company GSTIN to highlight
) -> "nx.DiGraph":
    """
    Build a directed weighted graph from a list of transactions.

    Each node = entity (GSTIN / company name).
    Each edge = transaction from → to with 'amount' as weight.
    Multiple transactions between the same pair are merged (sum of amounts).
    """
    if not NX_AVAILABLE:
        raise RuntimeError("NetworkX not installed")

    G = nx.DiGraph()

    for txn in transactions:
        src = str(txn.get(from_col, "")).strip()
        dst = str(txn.get(to_col, "")).strip()
        amt = float(txn.get(amount_col, 0) or 0)

        if not src or not dst or src == dst:
            continue  # Skip self-loops and empty nodes

        if G.has_edge(src, dst):
            G[src][dst]["weight"] += amt
            G[src][dst]["count"] += 1
        else:
            G.add_edge(src, dst, weight=amt, count=1)

    return G


def build_graph_from_dataframe(
    df: pd.DataFrame,
    from_col: str = "from_entity",
    to_col: str = "to_entity",
    amount_col: str = "amount",
) -> "nx.DiGraph":
    """Build graph directly from a pandas DataFrame."""
    if not NX_AVAILABLE:
        raise RuntimeError("NetworkX not installed")

    records = df[[from_col, to_col, amount_col]].to_dict(orient="records")
    return build_transaction_graph(records, from_col, to_col, amount_col)


def detect_cycles(G: "nx.DiGraph", max_cycle_length: int = 6) -> List[List[str]]:
    """
    Find all simple cycles in the graph up to `max_cycle_length`.
    Short cycles ( 2-4 nodes) are more suspicious than long ones.
    """
    if not NX_AVAILABLE:
        return []
    all_cycles = []
    for cycle in nx.simple_cycles(G):
        if len(cycle) <= max_cycle_length:
            all_cycles.append(cycle)
    return all_cycles


def calculate_cycle_risk(
    cycles: List[List[str]],
    G: "nx.DiGraph",
    total_transaction_volume: float,
) -> Dict[str, Any]:
    """
    Score circular trading risk based on detected cycles.

    Scoring logic:
    - More cycles = higher risk
    - Shorter cycles (2-3 nodes) are more suspicious
    - High monetary value in cycles = higher risk
    """
    if not cycles:
        return {
            "cycle_count": 0,
            "circular_volume": 0.0,
            "circular_volume_pct": 0.0,
            "risk_score": 0.0,
            "risk_level": "NONE",
            "suspicious_cycles": [],
        }

    # Calculate total money flowing through detected cycles
    cycle_volumes = []
    suspicious_cycles = []

    for cycle in cycles:
        cycle_vol = 0.0
        cycle_edges = []

        for i in range(len(cycle)):
            src = cycle[i]
            dst = cycle[(i + 1) % len(cycle)]
            if G.has_edge(src, dst):
                edge_wt = G[src][dst].get("weight", 0)
                cycle_vol += edge_wt
                cycle_edges.append({
                    "from": src,
                    "to": dst,
                    "amount": round(edge_wt, 2),
                    "transactions": G[src][dst].get("count", 1),
                })

        cycle_volumes.append(cycle_vol)
        suspicious_cycles.append({
            "entities": cycle,
            "length": len(cycle),
            "total_volume": round(cycle_vol, 2),
            "edges": cycle_edges,
            "suspicion": "HIGH" if len(cycle) <= 3 else "MEDIUM",
        })

    total_circular_vol = sum(cycle_volumes)
    circular_pct = (
        total_circular_vol / total_transaction_volume * 100
        if total_transaction_volume > 0 else 0.0
    )

    # Risk score (0-100)
    base_score = min(len(cycles) * 10, 50)           # Up to 50 from cycle count
    short_cycles = sum(1 for c in cycles if len(c) <= 3)
    short_bonus = min(short_cycles * 15, 30)          # Up to 30 from short cycles
    vol_bonus = min(circular_pct, 20)                  # Up to 20 from volume %
    risk_score = base_score + short_bonus + vol_bonus

    risk_level = (
        "CRITICAL" if risk_score >= 80
        else "HIGH" if risk_score >= 50
        else "MEDIUM" if risk_score >= 25
        else "LOW"
    )

    return {
        "cycle_count": len(cycles),
        "short_cycles_le3": short_cycles,
        "circular_volume": round(total_circular_vol, 2),
        "circular_volume_pct": round(circular_pct, 2),
        "risk_score": round(risk_score, 1),
        "risk_level": risk_level,
        "suspicious_cycles": suspicious_cycles[:20],  # Cap for readability
    }


def detect_circular_trading(
    transactions: List[Dict[str, Any]],
    from_col: str = "from_entity",
    to_col: str = "to_entity",
    amount_col: str = "amount",
    max_cycle_length: int = 6,
) -> Dict[str, Any]:
    """
    Full circular trading detection pipeline.

    Returns:
        {
          graph_nodes: int,
          graph_edges: int,
          cycles: list,
          risk: dict {cycle_count, risk_score, risk_level, ...},
          graph_data: { nodes: [...], edges: [...] }  # for D3 visualisation
        }
    """
    if not NX_AVAILABLE:
        return {"error": "NetworkX not installed", "risk_score": 0, "risk_level": "UNKNOWN"}

    if not transactions:
        return {
            "graph_nodes": 0, "graph_edges": 0,
            "cycles": [], "risk": {"risk_score": 0, "risk_level": "NONE"},
            "graph_data": {"nodes": [], "edges": []},
        }

    G = build_transaction_graph(transactions, from_col, to_col, amount_col)

    total_volume = sum(
        G[u][v]["weight"] for u, v in G.edges() if "weight" in G[u][v]
    )

    cycles = detect_cycles(G, max_cycle_length)
    risk = calculate_cycle_risk(cycles, G, total_volume)

    # Build D3-compatible graph data for frontend visualisation
    node_sizes = {}
    for node in G.nodes():
        in_vol = sum(G[u][node].get("weight", 0) for u in G.predecessors(node))
        out_vol = sum(G[node][v].get("weight", 0) for v in G.successors(node))
        node_sizes[node] = in_vol + out_vol

    # Mark nodes that appear in cycles
    cycle_nodes: Set[str] = set()
    for cycle in cycles:
        cycle_nodes.update(cycle)

    graph_data = {
        "nodes": [
            {
                "id": n,
                "label": n,
                "volume": round(node_sizes.get(n, 0), 2),
                "in_cycle": n in cycle_nodes,
                "degree": G.degree(n),
            }
            for n in G.nodes()
        ],
        "edges": [
            {
                "source": u,
                "target": v,
                "weight": round(G[u][v].get("weight", 0), 2),
                "count": G[u][v].get("count", 1),
                "in_cycle": (
                    any(
                        (u in c and v in c and
                         c[(c.index(u) + 1) % len(c)] == v)
                        for c in cycles if u in c
                    )
                ),
            }
            for u, v in G.edges()
        ],
    }

    return {
        "graph_nodes": G.number_of_nodes(),
        "graph_edges": G.number_of_edges(),
        "total_transaction_volume": round(total_volume, 2),
        "cycles": cycles[:50],       # Cap cycle list
        "risk": risk,
        "graph_data": graph_data,
    }


def detect_circular_trading_from_df(
    df: pd.DataFrame,
    from_col: str = "from_entity",
    to_col: str = "to_entity",
    amount_col: str = "amount",
) -> Dict[str, Any]:
    """Convenience wrapper that accepts a pandas DataFrame."""
    if df is None or df.empty:
        return {"error": "Empty dataframe", "risk_score": 0, "risk_level": "NONE"}

    required = [from_col, to_col, amount_col]
    missing = [c for c in required if c not in df.columns]
    if missing:
        return {"error": f"Missing columns: {missing}", "risk_score": 0}

    transactions = df[required].to_dict(orient="records")
    return detect_circular_trading(transactions, from_col, to_col, amount_col)
