"""
reasoning_trace.py – Step-by-Step Reasoning Logger

Builds a structured trace of every analytical step taken during a credit evaluation,
so the credit officer can verify and audit the AI's reasoning chain.
"""
from __future__ import annotations

import datetime
import json
import uuid
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional


@dataclass
class ReasoningStep:
    step_id: str
    agent: str
    step_type: str          # "data_load" | "computation" | "flag" | "score" | "decision"
    description: str
    inputs: Dict[str, Any] = field(default_factory=dict)
    output: Any = None
    risk_flags_raised: List[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.datetime.utcnow().isoformat())
    confidence: float = 1.0
    note: str = ""


class ReasoningTrace:
    """Collects and serialises all reasoning steps for a credit evaluation run."""

    def __init__(self, company_name: str, job_id: Optional[str] = None):
        self.company_name = company_name
        self.job_id = job_id or str(uuid.uuid4())
        self.created_at = datetime.datetime.utcnow().isoformat()
        self.steps: List[ReasoningStep] = []

    # ── Recording API ──────────────────────────────────────────────────────────

    def record(
        self,
        agent: str,
        step_type: str,
        description: str,
        inputs: Dict[str, Any] | None = None,
        output: Any = None,
        risk_flags: List[str] | None = None,
        confidence: float = 1.0,
        note: str = "",
    ) -> ReasoningStep:
        step = ReasoningStep(
            step_id=f"step_{len(self.steps) + 1:04d}",
            agent=agent,
            step_type=step_type,
            description=description,
            inputs=inputs or {},
            output=output,
            risk_flags_raised=risk_flags or [],
            confidence=confidence,
            note=note,
        )
        self.steps.append(step)
        return step

    def record_agent_score(
        self, agent: str, score: float, risk_flags: List[str], key_findings: List[str]
    ):
        self.record(
            agent=agent,
            step_type="score",
            description=f"{agent} computed score: {score:.1f}/100",
            output={"score": score},
            risk_flags=risk_flags,
            note=f"Key findings: {'; '.join(key_findings[:3])}",
        )

    def record_committee_decision(self, decision: str, composite: float, reasons: List[str]):
        self.record(
            agent="committee_agent",
            step_type="decision",
            description=f"Credit Committee Decision: {decision} (Score: {composite:.1f}/100)",
            output={"decision": decision, "composite_score": composite},
            note=" | ".join(reasons[:5]),
        )

    # ── Query API ──────────────────────────────────────────────────────────────

    def get_steps_by_agent(self, agent: str) -> List[ReasoningStep]:
        return [s for s in self.steps if s.agent == agent]

    def get_all_flags(self) -> List[str]:
        flags = []
        for step in self.steps:
            flags.extend(step.risk_flags_raised)
        return list(set(flags))

    def get_summary(self) -> Dict[str, Any]:
        return {
            "job_id": self.job_id,
            "company_name": self.company_name,
            "created_at": self.created_at,
            "total_steps": len(self.steps),
            "agents_involved": list({s.agent for s in self.steps}),
            "all_risk_flags": self.get_all_flags(),
        }

    # ── Serialisation ──────────────────────────────────────────────────────────

    def to_dict(self) -> Dict[str, Any]:
        return {
            "summary": self.get_summary(),
            "steps": [asdict(s) for s in self.steps],
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, default=str)

    def to_markdown(self) -> str:
        lines = [
            f"# Reasoning Trace: {self.company_name}",
            f"**Job ID**: `{self.job_id}`  **Generated**: {self.created_at}",
            "",
            "---",
            "",
        ]
        for step in self.steps:
            lines.append(f"## Step {step.step_id} — [{step.agent}] {step.step_type.upper()}")
            lines.append(f"**{step.description}**")
            if step.risk_flags_raised:
                lines.append(f"- Flags: {', '.join(step.risk_flags_raised)}")
            if step.note:
                lines.append(f"- Note: {step.note}")
            if step.output is not None:
                lines.append(f"- Output: `{step.output}`")
            lines.append(f"- Confidence: {step.confidence:.0%}")
            lines.append("")
        return "\n".join(lines)
