"""
base_agent.py – Abstract base class for all Intelli-Credit AI agents.

All agents follow the same interface and output schema.
"""
from __future__ import annotations

import logging
import time
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class AgentOutput:
    """Standardised output container for all agents."""

    def __init__(
        self,
        agent_name: str,
        score: float,               # 0-100 (higher = better / lower risk)
        risk_flags: List[str] = None,
        key_findings: List[str] = None,
        confidence: float = 0.8,
        raw_data: Dict = None,
    ):
        self.agent_name = agent_name
        self.score = round(max(0.0, min(100.0, score)), 1)
        self.risk_flags = risk_flags or []
        self.key_findings = key_findings or []
        self.confidence = round(max(0.0, min(1.0, confidence)), 2)
        self.raw_data = raw_data or {}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent_name": self.agent_name,
            "score": self.score,
            "risk_level": self._score_to_risk_level(),
            "risk_flags": self.risk_flags,
            "key_findings": self.key_findings,
            "confidence": self.confidence,
            "raw_data": self.raw_data,
        }

    def _score_to_risk_level(self) -> str:
        if self.score >= 75:
            return "LOW"
        elif self.score >= 55:
            return "MEDIUM"
        elif self.score >= 35:
            return "HIGH"
        else:
            return "CRITICAL"


class BaseAgent(ABC):
    """
    Abstract base for all Intelli-Credit agents.
    Subclasses implement analyse() and optionally _llm_enhance().
    """

    agent_name: str = "base_agent"

    def __init__(self, llm_enabled: bool = False, ollama_url: str = "http://localhost:11434"):
        self.llm_enabled = llm_enabled
        self.ollama_url = ollama_url
        self.logger = logging.getLogger(self.__class__.__name__)

    def run(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main entry point. Calls analyse(), optionally enhances with LLM,
        and returns standard output dict.
        """
        start = time.time()
        try:
            result = self.analyse(data)
            if not isinstance(result, AgentOutput):
                raise TypeError(f"{self.agent_name}.analyse() must return AgentOutput")

            output = result.to_dict()
            output["execution_time_ms"] = round((time.time() - start) * 1000, 1)
            output["status"] = "success"

            # Optional LLM narrative enhancement
            if self.llm_enabled:
                try:
                    narrative = self._llm_enhance(output, data)
                    if narrative:
                        output["llm_narrative"] = narrative
                except Exception as exc:
                    self.logger.warning("LLM enhancement failed: %s", exc)

            return output

        except Exception as exc:
            self.logger.error("Agent '%s' failed: %s", self.agent_name, exc, exc_info=True)
            return {
                "agent_name": self.agent_name,
                "score": 50.0,       # Neutral fallback score
                "risk_level": "MEDIUM",
                "risk_flags": [f"agent_error: {str(exc)[:100]}"],
                "key_findings": ["Agent encountered an error – manual review required."],
                "confidence": 0.0,
                "status": "error",
                "error": str(exc),
                "execution_time_ms": round((time.time() - start) * 1000, 1),
            }

    @abstractmethod
    def analyse(self, data: Dict[str, Any]) -> AgentOutput:
        """
        Core analysis method. Must be implemented by each agent.
        Args:
            data: Dictionary containing all relevant input data for the analysis.
        Returns:
            AgentOutput instance.
        """

    def _llm_enhance(self, output: Dict, data: Dict) -> Optional[str]:
        """
        Optionally call a local Ollama LLM to produce a narrative summary.
        Override in subclasses to customise the prompt.
        """
        try:
            import httpx
            prompt = self._build_llm_prompt(output, data)
            resp = httpx.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": "llama3",
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.1, "num_predict": 300},
                },
                timeout=30.0,
            )
            resp.raise_for_status()
            return resp.json().get("response", "").strip()
        except Exception as exc:
            self.logger.debug("LLM call failed: %s", exc)
            return None

    def _build_llm_prompt(self, output: Dict, data: Dict) -> str:
        """Build a prompt for the LLM. Override in subclasses."""
        findings = "\n".join(f"- {f}" for f in output.get("key_findings", []))
        return (
            f"You are a senior bank credit analyst. Summarise the following "
            f"{output.get('agent_name', 'credit')} findings in 3-4 professional sentences "
            f"suitable for a Credit Appraisal Memo:\n\n"
            f"Score: {output.get('score', 'N/A')}/100\n"
            f"Risk Level: {output.get('risk_level', 'N/A')}\n"
            f"Key Findings:\n{findings}\n\n"
            f"Write a concise, professional banking narrative:"
        )
