"""
governance_agent.py – Agent 4: Management & Governance Risk

Evaluates promoter concentration, shareholding risk, director changes,
and related-party transaction risks.
"""
from __future__ import annotations

import logging
from typing import Any, Dict

from agents.base_agent import BaseAgent, AgentOutput
from governance.promoter_network import (
    build_promoter_graph,
    analyse_promoter_concentration,
    compute_promoter_risk_score,
)
from governance.director_changes import compute_director_change_risk
from governance.related_party_transactions import analyse_rpt_transactions

logger = logging.getLogger(__name__)


class GovernanceAgent(BaseAgent):

    agent_name = "governance_agent"

    def analyse(self, data: Dict[str, Any]) -> AgentOutput:
        risk_flags: list[str] = []
        key_findings: list[str] = []
        component_scores: list[float] = []

        # ── 1. Promoter Network ───────────────────────────────────────────────
        promoters = data.get("promoters", [])
        shareholding = data.get("shareholding", {})
        if promoters or shareholding:
            try:
                G = build_promoter_graph(promoters, shareholding)
                concentration = analyse_promoter_concentration(G, shareholding)
                prom_score = compute_promoter_risk_score(G, concentration)
                component_scores.append(100 - prom_score)  # higher = better governance

                top_pct = concentration.get("top_promoter_pct", 0)
                level = concentration.get("concentration_level", "UNKNOWN")
                key_findings.append(f"Promoter shareholding: top holder {top_pct:.1f}% ({level}).")
                if level in ("CRITICAL", "HIGH"):
                    risk_flags.append("high_promoter_concentration")
                cross_holdings = concentration.get("cross_holdings", [])
                if cross_holdings:
                    risk_flags.append("cross_holdings_detected")
                    key_findings.append(f"{len(cross_holdings)} cross-holding relationships detected.")
            except Exception as e:
                logger.warning("Promoter analysis failed: %s", e)

        # ── 2. Director Changes ───────────────────────────────────────────────
        director_events = data.get("director_events", [])
        if director_events:
            try:
                dir_result = compute_director_change_risk(director_events)
                gov_score = dir_result.get("governance_score", 50.0)
                component_scores.append(gov_score)

                change_count = dir_result.get("change_count", 0)
                key_findings.append(
                    f"Director changes in last 2 years: {change_count} "
                    f"(governance score: {gov_score:.0f}/100)."
                )
                if dir_result.get("cfo_change"):
                    risk_flags.append("cfo_changed_recently")
                    key_findings.append("CFO changed recently – elevated governance risk.")
                if dir_result.get("multiple_key_exits"):
                    risk_flags.append("multiple_key_exits")
            except Exception as e:
                logger.warning("Director change analysis failed: %s", e)

        # ── 3. Related-Party Transactions ─────────────────────────────────────
        rpt_data = data.get("related_party_transactions", [])
        revenue = data.get("revenue", 0)
        if rpt_data:
            try:
                rpt_result = analyse_rpt_transactions(rpt_data, revenue)
                rpt_risk = rpt_result.get("rpt_risk_score", 0.0)
                component_scores.append(100 - rpt_risk)

                total_rpt = rpt_result.get("total_rpt_value", 0)
                rpt_pct = rpt_result.get("rpt_pct_revenue", 0)
                key_findings.append(
                    f"Related-party transactions: ₹{total_rpt:,.0f} ({rpt_pct:.1f}% of revenue)."
                )
                if rpt_result.get("promoter_entity_transactions"):
                    risk_flags.append("rpt_promoter_entities")
                if rpt_result.get("non_arms_length"):
                    risk_flags.append("rpt_non_arms_length")
                    key_findings.append("Non-arm's-length RPTs detected – possible fund diversion.")
                if rpt_result.get("intercompany_loans"):
                    risk_flags.append("rpt_intercompany_loans")
            except Exception as e:
                logger.warning("RPT analysis failed: %s", e)

        # ── Aggregate ─────────────────────────────────────────────────────────
        if component_scores:
            score = sum(component_scores) / len(component_scores)
        else:
            score = 60.0

        if not key_findings:
            key_findings.append("No governance data provided; moderate risk assumed.")

        confidence = 0.5 + 0.1 * len(component_scores)

        return AgentOutput(
            agent_name=self.agent_name,
            score=score,
            risk_flags=risk_flags,
            key_findings=key_findings,
            confidence=confidence,
            raw_data={"component_scores": component_scores},
        )
