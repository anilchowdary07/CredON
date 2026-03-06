"""
metadata_store.py – SQLite Metadata Database

Stores job status, company profiles, agent outputs, and committee decisions
using SQLAlchemy + aiosqlite for async access from FastAPI.
"""
from __future__ import annotations

import datetime
import json
import logging
import os
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

try:
    from sqlalchemy import (
        Column, String, Float, Integer, Text, DateTime, Boolean,
        create_engine, select, update, insert, MetaData
    )
    from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
    from sqlalchemy.orm import declarative_base, sessionmaker
    SA_AVAILABLE = True
except ImportError:
    SA_AVAILABLE = False
    logger.warning("SQLAlchemy not installed; metadata store unavailable.")

from config import METADATA_DB_PATH

DB_URL = f"sqlite+aiosqlite:///{METADATA_DB_PATH}"


if SA_AVAILABLE:
    Base = declarative_base()

    class AnalysisJob(Base):
        __tablename__ = "analysis_jobs"
        job_id = Column(String, primary_key=True)
        company_name = Column(String, index=True)
        status = Column(String, default="PENDING")  # PENDING | RUNNING | DONE | FAILED
        created_at = Column(DateTime, default=datetime.datetime.utcnow)
        completed_at = Column(DateTime, nullable=True)
        error_message = Column(Text, nullable=True)
        decision = Column(String, nullable=True)
        composite_score = Column(Float, nullable=True)

    class AgentResult(Base):
        __tablename__ = "agent_results"
        id = Column(Integer, primary_key=True, autoincrement=True)
        job_id = Column(String, index=True)
        agent_name = Column(String)
        score = Column(Float)
        risk_level = Column(String)
        risk_flags = Column(Text)   # JSON array
        key_findings = Column(Text) # JSON array
        confidence = Column(Float)
        raw_data = Column(Text)     # JSON blob

    class CamReport(Base):
        __tablename__ = "cam_reports"
        job_id = Column(String, primary_key=True)
        cam_json = Column(Text)     # Full CAM as JSON
        docx_path = Column(String, nullable=True)
        pdf_path = Column(String, nullable=True)
        generated_at = Column(DateTime, default=datetime.datetime.utcnow)

    class EvidenceGraph(Base):
        __tablename__ = "evidence_graphs"
        job_id = Column(String, primary_key=True)
        graph_json = Column(Text)   # Nodes/edges JSON
        created_at = Column(DateTime, default=datetime.datetime.utcnow)

    _engine = None
    _async_session_factory = None


def _get_engine():
    global _engine, _async_session_factory
    if _engine is None and SA_AVAILABLE:
        os.makedirs(os.path.dirname(os.path.abspath(METADATA_DB_PATH)), exist_ok=True)
        _engine = create_async_engine(DB_URL, echo=False)
        _async_session_factory = sessionmaker(_engine, class_=AsyncSession, expire_on_commit=False)
    return _engine


async def init_db():
    """Create all tables (call at startup)."""
    if not SA_AVAILABLE:
        return
    engine = _get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database initialised at %s", METADATA_DB_PATH)


async def get_session() -> "AsyncSession":
    if not SA_AVAILABLE or _async_session_factory is None:
        _get_engine()
    return _async_session_factory()


# ── Job CRUD ──────────────────────────────────────────────────────────────────

async def create_job(job_id: str, company_name: str) -> bool:
    if not SA_AVAILABLE:
        return False
    async with await get_session() as session:
        async with session.begin():
            session.add(AnalysisJob(job_id=job_id, company_name=company_name))
    return True


async def update_job_status(
    job_id: str,
    status: str,
    decision: Optional[str] = None,
    score: Optional[float] = None,
    error: Optional[str] = None,
):
    if not SA_AVAILABLE:
        return
    async with await get_session() as session:
        async with session.begin():
            stmt = (
                update(AnalysisJob)
                .where(AnalysisJob.job_id == job_id)
                .values(
                    status=status,
                    decision=decision,
                    composite_score=score,
                    error_message=error,
                    completed_at=datetime.datetime.utcnow() if status in ("DONE", "FAILED") else None,
                )
            )
            await session.execute(stmt)


async def get_job(job_id: str) -> Optional[Dict[str, Any]]:
    if not SA_AVAILABLE:
        return None
    async with await get_session() as session:
        result = await session.get(AnalysisJob, job_id)
        if result:
            return {
                "job_id": result.job_id,
                "company_name": result.company_name,
                "status": result.status,
                "created_at": str(result.created_at),
                "completed_at": str(result.completed_at),
                "decision": result.decision,
                "composite_score": result.composite_score,
                "error_message": result.error_message,
            }
    return None


# ── Agent Results CRUD ────────────────────────────────────────────────────────

async def save_agent_results(job_id: str, agent_outputs: Dict[str, Any]):
    if not SA_AVAILABLE:
        return
    async with await get_session() as session:
        async with session.begin():
            for agent_name, output in agent_outputs.items():
                if output is None:
                    continue
                session.add(AgentResult(
                    job_id=job_id,
                    agent_name=agent_name,
                    score=getattr(output, "score", 50.0),
                    risk_level=getattr(output, "risk_level", "MEDIUM"),
                    risk_flags=json.dumps(getattr(output, "risk_flags", [])),
                    key_findings=json.dumps(getattr(output, "key_findings", [])),
                    confidence=getattr(output, "confidence", 0.5),
                    raw_data=json.dumps(getattr(output, "raw_data", {}), default=str),
                ))


async def get_agent_results(job_id: str) -> List[Dict[str, Any]]:
    if not SA_AVAILABLE:
        return []
    async with await get_session() as session:
        result = await session.execute(
            select(AgentResult).where(AgentResult.job_id == job_id)
        )
        rows = result.scalars().all()
        return [
            {
                "agent_name": r.agent_name,
                "score": r.score,
                "risk_level": r.risk_level,
                "risk_flags": json.loads(r.risk_flags or "[]"),
                "key_findings": json.loads(r.key_findings or "[]"),
                "confidence": r.confidence,
            }
            for r in rows
        ]


# ── CAM CRUD ──────────────────────────────────────────────────────────────────

async def save_cam(job_id: str, cam: Dict[str, Any], docx_path: str = None, pdf_path: str = None):
    if not SA_AVAILABLE:
        return
    async with await get_session() as session:
        async with session.begin():
            existing = await session.get(CamReport, job_id)
            if existing:
                existing.cam_json = json.dumps(cam, default=str)
                existing.docx_path = docx_path
                existing.pdf_path = pdf_path
            else:
                session.add(CamReport(
                    job_id=job_id,
                    cam_json=json.dumps(cam, default=str),
                    docx_path=docx_path,
                    pdf_path=pdf_path,
                ))


async def get_cam(job_id: str) -> Optional[Dict[str, Any]]:
    if not SA_AVAILABLE:
        return None
    async with await get_session() as session:
        result = await session.get(CamReport, job_id)
        if result:
            return json.loads(result.cam_json)
    return None


# ── Evidence Graph CRUD ───────────────────────────────────────────────────────

async def save_evidence_graph(job_id: str, graph: Dict[str, Any]):
    if not SA_AVAILABLE:
        return
    async with await get_session() as session:
        async with session.begin():
            existing = await session.get(EvidenceGraph, job_id)
            if existing:
                existing.graph_json = json.dumps(graph, default=str)
            else:
                session.add(EvidenceGraph(job_id=job_id, graph_json=json.dumps(graph, default=str)))


async def get_evidence_graph(job_id: str) -> Optional[Dict[str, Any]]:
    if not SA_AVAILABLE:
        return None
    async with await get_session() as session:
        result = await session.get(EvidenceGraph, job_id)
        if result:
            return json.loads(result.graph_json)
    return None
