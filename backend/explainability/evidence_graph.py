"""
evidence_graph.py – Evidence Chain Graph Builder

Constructs a NetworkX directed graph linking:
    Document sources → Extracted findings → Risk flags → Agent decisions → Final verdict

Exports D3-compatible JSON for the frontend EvidenceExplorer component.
"""
from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

try:
    import networkx as nx
    NX_AVAILABLE = True
except ImportError:
    NX_AVAILABLE = False


def build_evidence_graph(
    agent_outputs: Dict[str, Any],
    committee_report: Dict[str, Any],
    source_documents: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Build full evidence graph from agent outputs and decision.

    Returns
    -------
    {
        "nodes": [...],
        "edges": [...],
        "summary": {...}
    }
    """
    nodes: List[Dict] = []
    edges: List[Dict] = []
    node_ids: set = set()

    def add_node(node_id: str, label: str, node_type: str, metadata: dict | None = None):
        if node_id not in node_ids:
            nodes.append({
                "id": node_id,
                "label": label,
                "type": node_type,  # source|finding|risk|agent|decision
                "metadata": metadata or {},
            })
            node_ids.add(node_id)

    def add_edge(src: str, dst: str, label: str = "", weight: float = 1.0):
        edges.append({"source": src, "target": dst, "label": label, "weight": weight})

    # ── Decision node (root) ───────────────────────────────────────────────────
    decision = committee_report.get("decision", "UNKNOWN")
    score = committee_report.get("composite_score", 0)
    decision_id = "decision_final"
    add_node(decision_id, f"Decision: {decision}\n(Score: {score:.1f})", "decision",
             {"decision": decision, "score": score})

    # ── Document sources ───────────────────────────────────────────────────────
    for i, doc in enumerate(source_documents or []):
        doc_id = f"doc_{i}"
        add_node(doc_id, doc, "source")

    # ── Agent nodes and findings ───────────────────────────────────────────────
    sub_scores = committee_report.get("sub_scores", {})
    for agent_name, output in agent_outputs.items():
        agent_id = f"agent_{agent_name}"
        agent_score = sub_scores.get(
            agent_name.replace("_agent", "").replace("financial_health", "financial_health"),
            getattr(output, "score", 50) if output else 50,
        )
        add_node(agent_id, f"{_format_agent_name(agent_name)}\n({agent_score:.0f}/100)",
                 "agent", {"score": float(agent_score)})
        add_edge(agent_id, decision_id, label=f"weight={_agent_weight(agent_name):.0%}")

        if output is None:
            continue

        # Findings
        for j, finding in enumerate(getattr(output, "key_findings", [])[:5]):
            finding_id = f"finding_{agent_name}_{j}"
            add_node(finding_id, finding[:80], "finding")
            add_edge(finding_id, agent_id)

        # Risk flags
        for flag in getattr(output, "risk_flags", []):
            flag_id = f"flag_{flag}"
            add_node(flag_id, _format_flag(flag), "risk", {"severity": _flag_severity(flag)})
            add_edge(flag_id, agent_id, label="risk")

    # ── Source → Finding links ─────────────────────────────────────────────────
    if source_documents:
        for i, _ in enumerate(source_documents):
            doc_id = f"doc_{i}"
            # Link doc to all agents (simplified; real system would track per-doc)
            for agent_name in agent_outputs:
                agent_id = f"agent_{agent_name}"
                if agent_id in node_ids:
                    add_edge(doc_id, agent_id, label="feeds")

    return {
        "nodes": nodes,
        "edges": edges,
        "summary": {
            "total_nodes": len(nodes),
            "total_edges": len(edges),
            "decision": decision,
            "composite_score": score,
            "risk_flags_count": len(committee_report.get("all_risk_flags", [])),
        },
    }


def graph_to_networkx(graph_data: Dict[str, Any]):
    """Convert our graph dict to a NetworkX DiGraph for advanced analysis."""
    if not NX_AVAILABLE:
        raise RuntimeError("NetworkX not available.")
    G = nx.DiGraph()
    for node in graph_data["nodes"]:
        G.add_node(node["id"], **node)
    for edge in graph_data["edges"]:
        G.add_edge(edge["source"], edge["target"], label=edge.get("label", ""))
    return G


def export_graph_json(graph_data: Dict[str, Any], indent: int = 2) -> str:
    """Serialise graph data to JSON string for frontend consumption."""
    return json.dumps(graph_data, indent=indent, default=str)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _format_agent_name(name: str) -> str:
    return name.replace("_agent", "").replace("_", " ").title() + " Agent"


def _format_flag(flag: str) -> str:
    return flag.replace("_", " ").title()


def _flag_severity(flag: str) -> str:
    critical = {"wilful_defaulter", "circular_trading_detected", "fraud_legal_flag", "nclt_proceedings"}
    high = {"dscr_below_benchmark", "gst_bank_mismatch_high", "negative_free_cash_flow",
            "high_promoter_concentration", "structural_fraud_risk"}
    if flag in critical:
        return "CRITICAL"
    if flag in high:
        return "HIGH"
    return "MEDIUM"


def _agent_weight(agent_name: str) -> float:
    from config import AGENT_WEIGHTS
    key = agent_name.replace("_agent", "")
    return AGENT_WEIGHTS.get(key, 0.1)
