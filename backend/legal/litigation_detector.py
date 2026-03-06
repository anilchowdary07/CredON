"""
litigation_detector.py – Legal risk detection from news, documents, and databases.

Analyses legal mentions from PDFs and news to produce a litigation risk score.
"""
from __future__ import annotations

import logging
import re
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


# Legal severity weights
SEVERITY_WEIGHTS = {
    "wilful_defaulter": 10,
    "fraud":            9,
    "money_laundering": 9,
    "insolvency":       8,
    "nclt":             7,
    "drt":              6,
    "criminal":         6,
    "sarfaesi":         5,
    "lok_adalat":       3,
    "arbitration":      4,
    "civil_suit":       3,
    "consumer_forum":   2,
    "labour_dispute":   2,
    "tax_notice":       3,
    "gst_notice":       3,
    "sebi_action":      5,
    "rbi_penalty":      5,
    "environment":      4,
    "other":            1,
}

KEYWORD_TO_CATEGORY = {
    "wilful defaulter": "wilful_defaulter",
    "wilful default": "wilful_defaulter",
    "fraud": "fraud",
    "fraudulent": "fraud",
    "money laundering": "money_laundering",
    "pmla": "money_laundering",
    "insolvency": "insolvency",
    "corporate insolvency resolution": "insolvency",
    "cirp": "insolvency",
    "nclt": "nclt",
    "nclat": "nclt",
    "national company law": "nclt",
    "drt": "drt",
    "debt recovery tribunal": "drt",
    "criminal complaint": "criminal",
    "fir": "criminal",
    "chargesheet": "criminal",
    "cheating": "criminal",
    "sarfaesi": "sarfaesi",
    "security interest": "sarfaesi",
    "one time settlement": "lok_adalat",
    "ots": "lok_adalat",
    "lok adalat": "lok_adalat",
    "arbitration": "arbitration",
    "arbitral award": "arbitration",
    "consumer complaint": "consumer_forum",
    "labour court": "labour_dispute",
    "income tax notice": "tax_notice",
    "tax demand": "tax_notice",
    "gst notice": "gst_notice",
    "gst demand": "gst_notice",
    "sebi": "sebi_action",
    "rbi penalty": "rbi_penalty",
    "environmental violation": "environment",
    "pollution control": "environment",
}


def classify_legal_mention(text: str) -> List[Dict[str, str]]:
    """
    Classify legal mentions in a text and return a list of found categories
    with severity weights.
    """
    lower = text.lower()
    found: Dict[str, int] = {}
    for keyword, category in KEYWORD_TO_CATEGORY.items():
        if keyword in lower:
            weight = SEVERITY_WEIGHTS.get(category, 1)
            if found.get(category, 0) < weight:
                found[category] = weight

    return [
        {"category": cat, "severity": wt, "trigger": True}
        for cat, wt in found.items()
    ]


def compute_litigation_score(
    cases: List[Dict[str, Any]],
    text_mentions: List[str] = None,
) -> Dict[str, Any]:
    """
    Compute a litigation risk score.

    Args:
        cases: List of structured case dicts:
               {"type": str, "status": "pending"|"resolved", "amount": float|None}
        text_mentions: List of raw text snippets containing legal mentions (from PDFs/news)

    Returns:
        {
          litigation_count, pending_count, resolved_count,
          total_claim_amount, litigation_score (0-100 higher=better),
          risk_level, findings
        }
    """
    all_categories: List[Dict] = []

    # From structured cases
    pending = [c for c in cases if "pending" in str(c.get("status", "")).lower()]
    resolved = [c for c in cases if "resolved" in str(c.get("status", "")).lower()]
    total_claim = sum(c.get("amount", 0) or 0 for c in cases)

    for case in cases:
        cat = case.get("type", "other").lower()
        severity = SEVERITY_WEIGHTS.get(cat, SEVERITY_WEIGHTS["other"])
        all_categories.append({"category": cat, "severity": severity})

    # From text mentions
    if text_mentions:
        for text in text_mentions:
            all_categories.extend(classify_legal_mention(text))

    # Compute raw penalty
    total_severity = sum(c["severity"] for c in all_categories)
    pending_penalty = len(pending) * 5
    claim_penalty = min(total_claim / 10_000_000, 30)  # Scale claims to max 30 pts

    penalty = total_severity + pending_penalty + claim_penalty
    litigation_score = max(0, 100 - penalty)

    # Determine risk level
    critical_categories = {"wilful_defaulter", "fraud", "money_laundering", "insolvency"}
    has_critical = any(c["category"] in critical_categories for c in all_categories)

    risk_level = (
        "CRITICAL" if has_critical or litigation_score < 25
        else "HIGH" if litigation_score < 50
        else "MEDIUM" if litigation_score < 75
        else "LOW"
    )

    # Findings
    findings = []
    if has_critical:
        critical_found = [c["category"] for c in all_categories if c["category"] in critical_categories]
        findings.append(f"CRITICAL legal flags: {', '.join(set(critical_found))}.")
    if pending:
        findings.append(f"{len(pending)} pending legal case(s) – ongoing liability.")
    if total_claim > 0:
        findings.append(f"Total claims: ₹{total_claim:,.0f}.")
    if not cases and not text_mentions:
        findings.append("No litigation data found – unable to assess legal risk fully.")

    return {
        "litigation_count": len(cases),
        "pending_count": len(pending),
        "resolved_count": len(resolved),
        "total_claim_amount": round(total_claim, 2),
        "categories_found": list({c["category"] for c in all_categories}),
        "has_critical_flags": has_critical,
        "litigation_score": round(litigation_score, 1),
        "risk_level": risk_level,
        "findings": findings,
    }


def screen_text_for_legal_risk(texts: List[str]) -> Dict[str, Any]:
    """
    Quickly screen a list of text snippets (from PDFs or news) for legal risks.
    Returns a consolidated risk snapshot.
    """
    all_mentions: List[Dict] = []
    for text in texts:
        mentions = classify_legal_mention(text)
        all_mentions.extend(mentions)

    if not all_mentions:
        return {
            "mentions_found": 0,
            "categories": [],
            "risk_level": "LOW",
            "summary": "No legal risk keywords detected in provided texts.",
        }

    categories = list({m["category"] for m in all_mentions})
    max_severity = max(m["severity"] for m in all_mentions)
    total_severity = sum(m["severity"] for m in all_mentions)

    risk_level = (
        "CRITICAL" if max_severity >= 9
        else "HIGH" if max_severity >= 6 or total_severity >= 20
        else "MEDIUM" if max_severity >= 3
        else "LOW"
    )

    return {
        "mentions_found": len(all_mentions),
        "categories": categories,
        "max_severity": max_severity,
        "total_severity": total_severity,
        "risk_level": risk_level,
        "summary": f"Found {len(all_mentions)} legal mention(s) across {len(categories)} categorie(s).",
    }
