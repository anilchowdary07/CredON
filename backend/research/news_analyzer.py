"""
news_analyzer.py – Sentiment and risk keyword analysis of scraped news articles.

Performs rule-based NLP to classify news as positive/negative/neutral
and extract key risk signals relevant to credit decisions.
"""
from __future__ import annotations

import re
import logging
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

# ── Keyword Lexicon ───────────────────────────────────────────────────────────

NEGATIVE_KEYWORDS = {
    "critical": [
        "fraud", "cheating", "money laundering", "arrested", "raid", "fir",
        "chargesheet", "nclt admitted", "insolvency", "liquidation", "wilful defaulter",
        "ponzi", "scam", "cbi", "ed raid",
    ],
    "high": [
        "npa", "default", "restructured", "drt", "obc", "sarfaesi", "one time settlement",
        "ots", "corporate insolvency", "resolution professional", "write-off",
        "criminal complaint", "cheque bounce",
    ],
    "medium": [
        "litigation", "arbitration", "court case", "dispute", "penalty", "notice",
        "income tax", "gst notice", "sebi notice", "rbi action", "show cause",
        "losses", "revenue decline", "layoffs", "restructuring",
    ],
    "low": [
        "weak", "concerns", "challenges", "slowdown", "headwinds", "pressure",
        "volatile", "uncertainty", "risk", "investigation",
    ],
}

POSITIVE_KEYWORDS = [
    "profit growth", "revenue growth", "expansion", "new contract", "order book",
    "award", "recognition", "credit rating upgrade", "ipo", "acquisition",
    "joint venture", "export growth", "market share", "innovation", "turnaround",
    "dividend", "bonus", "buyback", "government contract",
]

LEGAL_TRIGGERS = [
    "nclt", "drt", "nclat", "high court", "supreme court", "cci",
    "sebi", "rbi", "enforcement directorate", "cbi", "income tax department",
    "gst department", "sarfaesi", "lok adalat",
]


def _score_text(text: str) -> Tuple[int, List[str]]:
    """
    Score a text block on a risk scale (-10 to +10).
    Returns (score, found_keywords).
    """
    lower = text.lower()
    score = 0
    found = []

    # Negative
    for severity, keywords in NEGATIVE_KEYWORDS.items():
        multiplier = {"critical": -4, "high": -3, "medium": -2, "low": -1}[severity]
        for kw in keywords:
            if kw in lower:
                score += multiplier
                found.append(f"[-] {kw} ({severity})")

    # Positive
    for kw in POSITIVE_KEYWORDS:
        if kw in lower:
            score += 2
            found.append(f"[+] {kw}")

    return score, found


def classify_sentiment(score: int) -> str:
    """Convert raw score to sentiment label."""
    if score >= 3:
        return "POSITIVE"
    elif score >= 0:
        return "NEUTRAL"
    elif score >= -4:
        return "CAUTIONARY"
    elif score >= -8:
        return "NEGATIVE"
    else:
        return "VERY_NEGATIVE"


def analyse_article(article: Dict[str, str]) -> Dict[str, Any]:
    """
    Analyse a single scraped article.

    Input dict should have keys: title, body/text, href/url
    """
    title = article.get("title", "")
    body = article.get("body", article.get("text", ""))
    url = article.get("href", article.get("url", ""))

    full_text = f"{title} {body}"
    title_score, title_keywords = _score_text(title)
    body_score, body_keywords = _score_text(body)

    # Weight title higher
    total_score = title_score * 2 + body_score
    all_keywords = title_keywords + body_keywords

    # Detect legal mentions
    lower_text = full_text.lower()
    legal_entities = [t for t in LEGAL_TRIGGERS if t in lower_text]

    sentiment = classify_sentiment(total_score)

    return {
        "url": url,
        "title": title[:200],
        "score": total_score,
        "sentiment": sentiment,
        "keywords_found": list(set(all_keywords))[:15],
        "legal_entities": legal_entities,
        "has_legal_mention": bool(legal_entities),
        "risk_level": (
            "CRITICAL" if total_score <= -8
            else "HIGH" if total_score <= -4
            else "MEDIUM" if total_score <= -1
            else "LOW"
        ),
    }


def analyse_news_batch(articles: List[Dict]) -> Dict[str, Any]:
    """
    Analyse a batch of news articles and produce an aggregate risk report.

    Returns:
        {
          total_articles, avg_score, sentiment_distribution,
          risk_level, key_findings, analysed_articles
        }
    """
    if not articles:
        return {
            "total_articles": 0,
            "avg_score": 0,
            "sentiment_distribution": {},
            "risk_level": "LOW",
            "key_findings": [],
            "analysed_articles": [],
        }

    analysed = [analyse_article(a) for a in articles]
    scores = [a["score"] for a in analysed]
    avg_score = sum(scores) / len(scores)

    sentiment_dist: Dict[str, int] = {}
    for a in analysed:
        s = a["sentiment"]
        sentiment_dist[s] = sentiment_dist.get(s, 0) + 1

    # Critical articles (most negative)
    critical = [a for a in analysed if a["risk_level"] in ("CRITICAL", "HIGH")]
    legal_articles = [a for a in analysed if a["has_legal_mention"]]

    # Key findings
    findings = []
    if critical:
        findings.append(f"{len(critical)} high/critical risk news article(s) found.")
    if legal_articles:
        entities = set()
        for la in legal_articles:
            entities.update(la["legal_entities"])
        findings.append(f"Legal/regulatory mentions: {', '.join(entities)}.")

    all_keywords = []
    for a in analysed:
        all_keywords.extend(a["keywords_found"])

    # Top repeated risk terms
    from collections import Counter
    top_keywords = [kw for kw, _ in Counter(all_keywords).most_common(10)]
    if top_keywords:
        findings.append(f"Recurring risk terms: {', '.join(top_keywords[:5])}.")

    # Aggregate risk
    negative_count = sum(1 for a in analysed if a["sentiment"] in ("NEGATIVE", "VERY_NEGATIVE", "CAUTIONARY"))
    negative_pct = negative_count / len(analysed) * 100

    if avg_score <= -6 or any(a["risk_level"] == "CRITICAL" for a in analysed):
        overall_risk = "CRITICAL"
    elif avg_score <= -3 or negative_pct >= 60:
        overall_risk = "HIGH"
    elif avg_score <= -1 or negative_pct >= 40:
        overall_risk = "MEDIUM"
    else:
        overall_risk = "LOW"

    news_score = max(0, min(100, 50 + avg_score * 5))  # Map score to 0-100

    return {
        "total_articles": len(articles),
        "avg_score": round(avg_score, 2),
        "news_score": round(news_score, 1),   # Higher = better news
        "sentiment_distribution": sentiment_dist,
        "risk_level": overall_risk,
        "key_findings": findings,
        "legal_mentions": bool(legal_articles),
        "analysed_articles": analysed,
    }
