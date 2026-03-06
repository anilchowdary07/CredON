"""
director_changes.py – Track and analyse director changes as a governance risk signal.

Frequent director changes (especially CFO/CEO) are often early warning signs
of financial distress or governance issues.
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


CRITICAL_ROLES = {"cfo", "ceo", "managing director", "whole time director",
                  "executive director", "coo", "president"}


def parse_director_events(events: List[Dict[str, Any]]) -> List[Dict]:
    """
    Normalise raw director change event records.

    Expected input per record:
    {
      "name": str,
      "role": str,
      "event_type": "appointment" | "resignation" | "removal",
      "date": "YYYY-MM-DD" or "DD-MM-YYYY"
    }
    """
    normalised = []
    for ev in events:
        try:
            date_str = str(ev.get("date", ""))
            date = None
            for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
                try:
                    date = datetime.strptime(date_str, fmt)
                    break
                except ValueError:
                    continue

            normalised.append({
                "name": ev.get("name", "Unknown"),
                "role": ev.get("role", "").strip().lower(),
                "event_type": ev.get("event_type", "unknown").lower(),
                "date": date,
            })
        except Exception:
            continue
    return normalised


def compute_director_change_risk(
    director_events: List[Dict[str, Any]],
    lookback_years: int = 2,
    change_threshold: int = 3,
) -> Dict[str, Any]:
    """
    Analyse director change events for governance risk signals.

    Args:
        director_events: raw event list (see parse_director_events)
        lookback_years: analysis window in years (default 2)
        change_threshold: number of changes above which we flag risk

    Returns:
        Structured risk assessment dict.
    """
    events = parse_director_events(director_events)
    cutoff = datetime.now() - timedelta(days=lookback_years * 365)

    recent_events = [e for e in events if e["date"] and e["date"] >= cutoff]
    total_changes = len(recent_events)

    resignations = [e for e in recent_events if "resign" in e["event_type"]]
    appointments = [e for e in recent_events if "appoint" in e["event_type"]]
    removals = [e for e in recent_events if "removal" in e["event_type"] or "removal" == e["event_type"]]

    # Flag rapid exits of critical roles
    critical_exits = [
        e for e in resignations
        if any(cr in e["role"] for cr in CRITICAL_ROLES)
    ]

    # Multiple CFO changes = red flag
    cfo_changes = [e for e in recent_events if "cfo" in e["role"]]

    findings = []
    risk_flags = []

    if total_changes >= change_threshold:
        findings.append(
            f"{total_changes} director changes in the past {lookback_years} year(s) – elevated governance risk."
        )
        risk_flags.append("high_director_turnover")

    if critical_exits:
        findings.append(
            f"{len(critical_exits)} critical role resignation(s): "
            f"{', '.join(set(e['role'] for e in critical_exits))}."
        )
        risk_flags.append("critical_role_exits")

    if len(cfo_changes) >= 2:
        findings.append(f"CFO changed {len(cfo_changes)} times – accounting instability risk.")
        risk_flags.append("multiple_cfo_changes")

    # Score (0-100, higher = better governance)
    penalty = (
        min(total_changes, 10) * 5 +
        len(critical_exits) * 15 +
        len(cfo_changes) * 10 +
        len(removals) * 10
    )
    governance_score = max(0, 100 - penalty)

    risk_level = (
        "HIGH" if governance_score < 40
        else "MEDIUM" if governance_score < 70
        else "LOW"
    )

    return {
        "total_director_changes": total_changes,
        "resignations": len(resignations),
        "appointments": len(appointments),
        "removals": len(removals),
        "critical_role_exits": len(critical_exits),
        "cfo_changes_in_period": len(cfo_changes),
        "governance_score": governance_score,
        "risk_level": risk_level,
        "risk_flags": risk_flags,
        "key_findings": findings,
        "lookback_years": lookback_years,
    }
