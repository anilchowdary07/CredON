"""
legal_agent.py – Agent 5: Legal & Regulatory Risk

Analyses litigation history, compliance status, and regulatory flags.
"""
from __future__ import annotations

import logging
from typing import Any, Dict

from agents.base_agent import BaseAgent, AgentOutput
from legal.litigation_detector import compute_litigation_score, screen_text_for_legal_risk
from legal.compliance_checker import check_compliance, extract_compliance_from_text

logger = logging.getLogger(__name__)


class LegalAgent(BaseAgent):

    agent_name = "legal_agent"

    def analyse(self, data: Dict[str, Any]) -> AgentOutput:
        risk_flags: list[str] = []
        key_findings: list[str] = []
        component_scores: list[float] = []

        # ── 1. Litigation History ─────────────────────────────────────────────
        legal_cases = data.get("legal_cases", [])
        news_texts = data.get("news_texts", [])
        scraped_texts = data.get("scraped_texts", [])
        all_texts = news_texts + scraped_texts

        if legal_cases or all_texts:
            try:
                lit_result = compute_litigation_score(legal_cases, all_texts)
                lit_score = lit_result.get("litigation_score", 0.0)
                # Invert: high litigation = low credit score
                component_scores.append(100 - lit_score)

                total_cases = lit_result.get("total_cases", len(legal_cases))
                severity = lit_result.get("severity_level", "LOW")
                key_findings.append(
                    f"Litigation: {total_cases} cases/mentions found "
                    f"(severity: {severity}, score: {lit_score:.0f}/100)."
                )
                if lit_result.get("wilful_defaulter_flag"):
                    risk_flags.append("wilful_defaulter")
                    key_findings.append("CRITICAL: Entity flagged as Wilful Defaulter.")
                    component_scores.append(0)  # Hard penalty
                if lit_result.get("fraud_flag"):
                    risk_flags.append("fraud_legal_flag")
                    key_findings.append("Fraud-related legal proceedings detected.")
                if lit_result.get("nclt_flag"):
                    risk_flags.append("nclt_proceedings")
                    key_findings.append("NCLT / IBC insolvency proceedings detected.")
                if lit_result.get("drt_flag"):
                    risk_flags.append("drt_proceedings")
            except Exception as e:
                logger.warning("Litigation analysis failed: %s", e)

        # ── 2. Text Screening ─────────────────────────────────────────────────
        if all_texts:
            try:
                screen_result = screen_text_for_legal_risk(all_texts)
                text_risk = screen_result.get("text_risk_score", 0.0)
                mentions = screen_result.get("high_risk_mentions", [])
                if mentions:
                    key_findings.append(f"Legal keywords found in research: {', '.join(mentions[:5])}.")
                    if text_risk > 50:
                        risk_flags.append("high_risk_keywords_in_news")
            except Exception as e:
                logger.warning("Text screening failed: %s", e)

        # ── 3. Regulatory Compliance ──────────────────────────────────────────
        compliance_data = data.get("compliance_data", {})
        doc_texts = data.get("document_texts", [])
        if not compliance_data and doc_texts:
            try:
                compliance_data = extract_compliance_from_text(doc_texts)
            except Exception as e:
                logger.warning("Compliance extraction failed: %s", e)

        if compliance_data:
            try:
                comp_result = check_compliance(compliance_data)
                comp_score = comp_result.get("compliance_score", 50.0)
                component_scores.append(comp_score)

                violations = comp_result.get("violations", [])
                key_findings.append(
                    f"Regulatory compliance score: {comp_score:.0f}/100 "
                    f"({len(violations)} violations)."
                )
                if violations:
                    key_findings.append(f"Compliance issues: {', '.join(violations[:3])}.")
                    if any("GST" in v for v in violations):
                        risk_flags.append("gst_compliance_issue")
                    if any("MCA" in v for v in violations):
                        risk_flags.append("mca_filing_default")
            except Exception as e:
                logger.warning("Compliance check failed: %s", e)

        # ── Aggregate ─────────────────────────────────────────────────────────
        if component_scores:
            score = sum(component_scores) / len(component_scores)
        else:
            score = 70.0  # Assume low legal risk if no data

        if not key_findings:
            key_findings.append("No legal data provided; low risk assumed by default.")

        # Hard block for wilful defaulter
        if "wilful_defaulter" in risk_flags:
            score = 0.0

        confidence = 0.4 + 0.1 * len(component_scores)

        return AgentOutput(
            agent_name=self.agent_name,
            score=score,
            risk_flags=risk_flags,
            key_findings=key_findings,
            confidence=confidence,
            raw_data={"component_scores": component_scores},
        )
