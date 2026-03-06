"""
agent_orchestrator.py – Multi-Agent Pipeline Orchestrator

Coordinates the end-to-end credit analysis workflow:
  1. Ingest documents and structured data
  2. Run 7 specialist agents (parallel where safe)
  3. Run credit committee aggregation
  4. Generate CAM and evidence graph
  5. Persist all results to metadata store

All steps are async-safe and FastAPI-compatible.
"""
from __future__ import annotations

import asyncio
import datetime
import logging
import os
import traceback
import uuid
from typing import Any, Dict, List, Optional

from agents.base_agent import AgentOutput
from agents.financial_health_agent import FinancialHealthAgent
from agents.cashflow_agent import CashFlowAgent
from agents.fraud_agent import FraudAgent
from agents.governance_agent import GovernanceAgent
from agents.legal_agent import LegalAgent
from agents.sector_agent import SectorAgent
from agents.operational_agent import OperationalAgent
from agents.committee_agent import run_committee
from cam.cam_generator import generate_cam
from cam.report_exporter import export_to_docx, export_to_pdf
from explainability.evidence_graph import build_evidence_graph
from explainability.reasoning_trace import ReasoningTrace
from database import metadata_store as db
from config import OUTPUT_DIR

logger = logging.getLogger(__name__)

# ── Agent registry ─────────────────────────────────────────────────────────────
_AGENT_CLASSES = {
    "financial_health_agent": FinancialHealthAgent,
    "cashflow_agent": CashFlowAgent,
    "fraud_agent": FraudAgent,
    "governance_agent": GovernanceAgent,
    "legal_agent": LegalAgent,
    "sector_agent": SectorAgent,
    "operational_agent": OperationalAgent,
}


async def run_full_analysis(
    payload: Dict[str, Any],
    job_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Master orchestration function.

    Parameters
    ----------
    payload : Merged data dict with all financial, legal, fraud inputs.
    job_id  : Unique identifier for this analysis run.

    Returns
    -------
    Full result dict including decision, CAM, evidence graph, and trace.
    """
    job_id = job_id or str(uuid.uuid4())
    company_name = payload.get("company_name", "Unknown")
    trace = ReasoningTrace(company_name=company_name, job_id=job_id)

    # ── Create job record ─────────────────────────────────────────────────────
    await db.create_job(job_id, company_name)
    await db.update_job_status(job_id, "RUNNING")

    try:
        trace.record("orchestrator", "data_load", f"Started analysis for {company_name}",
                     inputs={"keys": list(payload.keys())})

        # ── Run agents ────────────────────────────────────────────────────────
        agent_outputs: Dict[str, Optional[AgentOutput]] = {}

        # Run agents concurrently using asyncio.gather via thread pool
        agent_tasks = {
            name: asyncio.get_event_loop().run_in_executor(None, _run_agent_sync, cls, payload)
            for name, cls in _AGENT_CLASSES.items()
        }
        results = await asyncio.gather(*agent_tasks.values(), return_exceptions=True)
        for name, result in zip(agent_tasks.keys(), results):
            if isinstance(result, Exception):
                logger.error("Agent %s failed: %s", name, result)
                agent_outputs[name] = None
            else:
                agent_outputs[name] = result
                trace.record_agent_score(
                    name,
                    result.score,
                    result.risk_flags,
                    result.key_findings,
                )

        # ── Credit Committee ───────────────────────────────────────────────────
        loan_request = {
            "loan_amount": payload.get("loan_amount", 0),
            "tenure_months": payload.get("tenure_months", 60),
            "purpose": payload.get("loan_purpose", ""),
            "company_name": company_name,
        }
        committee_report = run_committee(agent_outputs, loan_request)
        decision = committee_report.get("decision", "PENDING")
        composite = committee_report.get("composite_score", 0)
        trace.record_committee_decision(decision, composite, committee_report.get("reasons", []))

        # Add credit grade to committee report for CAM
        committee_report.setdefault("loan_structure", {})["credit_grade"] = committee_report.get("credit_grade", "N/A")

        # ── Save agent results ─────────────────────────────────────────────────
        await db.save_agent_results(job_id, agent_outputs)

        # ── Generate CAM ───────────────────────────────────────────────────────
        cam = generate_cam(payload, agent_outputs, committee_report, job_id=job_id)
        output_dir = os.path.join(OUTPUT_DIR, job_id)
        os.makedirs(output_dir, exist_ok=True)

        docx_path = pdf_path = None
        try:
            docx_path = export_to_docx(cam, os.path.join(output_dir, "cam_report.docx"))
        except Exception as e:
            logger.warning("DOCX generation failed: %s", e)
        try:
            pdf_path = export_to_pdf(cam, os.path.join(output_dir, "cam_report.pdf"))
        except Exception as e:
            logger.warning("PDF generation failed: %s", e)

        await db.save_cam(job_id, cam, docx_path, pdf_path)

        # ── Evidence Graph ─────────────────────────────────────────────────────
        source_docs = payload.get("source_documents", [])
        evidence = build_evidence_graph(agent_outputs, committee_report, source_docs)
        await db.save_evidence_graph(job_id, evidence)

        # ── Update job status ──────────────────────────────────────────────────
        await db.update_job_status(job_id, "DONE", decision=decision, score=composite)

        return {
            "job_id": job_id,
            "company_name": company_name,
            "status": "DONE",
            "decision": decision,
            "composite_score": composite,
            "credit_grade": committee_report.get("credit_grade"),
            "sub_scores": committee_report.get("sub_scores", {}),
            "loan_structure": committee_report.get("loan_structure", {}),
            "conditions": committee_report.get("conditions", []),
            "all_risk_flags": committee_report.get("all_risk_flags", []),
            "hard_blocks": committee_report.get("hard_blocks", []),
            "reasons": committee_report.get("reasons", []),
            "confidence": committee_report.get("confidence", 0.5),
            "cam": cam,
            "evidence_graph": evidence,
            "reasoning_trace": trace.to_dict(),
            "output_files": {
                "docx": docx_path,
                "pdf": pdf_path,
            },
        }

    except Exception as e:
        tb = traceback.format_exc()
        logger.error("Orchestration failed for job %s: %s\n%s", job_id, e, tb)
        await db.update_job_status(job_id, "FAILED", error=str(e))
        return {
            "job_id": job_id,
            "status": "FAILED",
            "error": str(e),
        }


def _run_agent_sync(agent_cls, data: Dict[str, Any]) -> AgentOutput:
    """Run an agent synchronously (executed in thread pool by asyncio.gather)."""
    agent = agent_cls()
    return agent.run(data)


# ── Convenience wrapper ────────────────────────────────────────────────────────

async def get_job_status(job_id: str) -> Dict[str, Any]:
    result = await db.get_job(job_id)
    return result or {"job_id": job_id, "status": "NOT_FOUND"}


async def get_agent_reports(job_id: str) -> List[Dict[str, Any]]:
    return await db.get_agent_results(job_id)


async def get_cam_report(job_id: str) -> Optional[Dict[str, Any]]:
    return await db.get_cam(job_id)


async def get_evidence(job_id: str) -> Optional[Dict[str, Any]]:
    return await db.get_evidence_graph(job_id)
