"""
main.py – Intelli-Credit FastAPI Application

Endpoints:
    POST /api/upload           Upload documents for a company
    POST /api/analyze          Trigger full AI analysis
    GET  /api/status/{job_id}  Poll analysis job status
    GET  /api/results/{job_id} Full analysis results
    GET  /api/agents/{job_id}  Individual agent reports
    GET  /api/decision/{job_id}Credit committee decision
    GET  /api/cam/{job_id}     Download CAM (JSON / DOCX / PDF)
    GET  /api/evidence/{job_id}Evidence graph for visualisation
    POST /api/demo/load-sample Load demo company data
    GET  /api/health           Health check
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import uuid
from contextlib import asynccontextmanager
from typing import Any, Dict, Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
import io

from config import UPLOAD_DIR, CORS_ORIGINS, API_HOST, API_PORT
from database import metadata_store as db
from orchestrator.agent_orchestrator import (
    run_full_analysis,
    get_job_status,
    get_agent_reports,
    get_cam_report,
    get_evidence,
)
from ingest.pdf_parser import parse_pdf, parse_text_document
from ingest.table_extractor import ingest_gst_csv, ingest_bank_statement_csv, ingest_transaction_csv

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
logger = logging.getLogger(__name__)

# ── In-memory job store (supplements DB for fast status polls) ─────────────────
_job_store: Dict[str, Dict] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown hooks."""
    logger.info("Intelli-Credit backend starting…")
    await db.init_db()
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    yield
    logger.info("Intelli-Credit backend shutdown.")


app = FastAPI(
    title="Intelli-Credit API",
    description="AI-powered Corporate Credit Decisioning Engine",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Health ───────────────────────────────────────────────────────────────────

@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "Intelli-Credit", "version": "1.0.0"}


# ─── Upload ───────────────────────────────────────────────────────────────────

@app.post("/api/upload")
async def upload_documents(
    company_name: str = Form(...),
    files: list[UploadFile] = File(...),
):
    """
    Upload one or more documents (PDF, CSV) for a company.
    Returns a session_id to pass to /api/analyze.
    """
    session_id = str(uuid.uuid4())
    session_dir = os.path.join(UPLOAD_DIR, session_id)
    os.makedirs(session_dir, exist_ok=True)

    saved = []
    for upload in files:
        # Validate file type
        ext = os.path.splitext(upload.filename or "")[1].lower()
        if ext not in (".pdf", ".csv", ".xlsx", ".json", ".txt"):
            raise HTTPException(400, f"Unsupported file type: {ext}")
        dest = os.path.join(session_dir, upload.filename)
        content = await upload.read()
        with open(dest, "wb") as f:
            f.write(content)
        saved.append({"filename": upload.filename, "size": len(content)})

    _job_store[session_id] = {
        "session_id": session_id,
        "company_name": company_name,
        "files": saved,
        "status": "UPLOADED",
    }
    return {"session_id": session_id, "company_name": company_name, "files": saved}


# ─── Analyze ──────────────────────────────────────────────────────────────────

@app.post("/api/analyze")
async def run_analysis(
    background_tasks: BackgroundTasks,
    body: Dict[str, Any],
):
    """
    Trigger a full credit analysis. Accepts a JSON payload with company data.
    Returns a job_id for polling.

    Payload schema (all optional except company_name):
    {
        "company_name": str,
        "session_id": str,        # from /api/upload
        "loan_amount": float,
        "tenure_months": int,
        "sector": str,
        "revenue": float,
        "net_profit": float,
        ...                       # all financial fields
    }
    """
    job_id = str(uuid.uuid4())
    body["_job_id"] = job_id

    # Merge uploaded files if session_id provided
    session_id = body.get("session_id")
    if session_id:
        body = await _merge_uploaded_files(session_id, body)

    _job_store[job_id] = {"job_id": job_id, "status": "PENDING"}
    background_tasks.add_task(_analysis_task, job_id, body)
    return {"job_id": job_id, "status": "PENDING", "message": "Analysis started."}


async def _analysis_task(job_id: str, payload: Dict[str, Any]):
    _job_store[job_id]["status"] = "RUNNING"
    result = await run_full_analysis(payload, job_id=job_id)
    _job_store[job_id] = {**_job_store.get(job_id, {}), **result}


# ─── Status ───────────────────────────────────────────────────────────────────

@app.get("/api/status/{job_id}")
async def job_status(job_id: str):
    # Fast in-memory lookup first
    mem = _job_store.get(job_id)
    if mem:
        return {"job_id": job_id, "status": mem.get("status", "UNKNOWN")}
    db_status = await get_job_status(job_id)
    if not db_status:
        raise HTTPException(404, f"Job {job_id} not found.")
    return db_status


# ─── Results ──────────────────────────────────────────────────────────────────

@app.get("/api/results/{job_id}")
async def get_results(job_id: str):
    """Full analysis result for a completed job."""
    mem = _job_store.get(job_id, {})
    if mem.get("status") == "DONE":
        # Strip large blobs for general results endpoint
        return {k: v for k, v in mem.items() if k not in ("cam", "reasoning_trace")}
    db_job = await get_job_status(job_id)
    if not db_job:
        raise HTTPException(404, f"Job {job_id} not found.")
    return db_job


# ─── Agent Reports ────────────────────────────────────────────────────────────

@app.get("/api/agents/{job_id}")
async def get_agent_report(job_id: str):
    """Individual agent scores and findings."""
    mem = _job_store.get(job_id, {})
    if "sub_scores" in mem:
        return {
            "job_id": job_id,
            "sub_scores": mem.get("sub_scores"),
            "all_risk_flags": mem.get("all_risk_flags"),
        }
    reports = await get_agent_reports(job_id)
    if not reports:
        raise HTTPException(404, f"No agent results for job {job_id}.")
    return {"job_id": job_id, "agents": reports}


# ─── Decision ─────────────────────────────────────────────────────────────────

@app.get("/api/decision/{job_id}")
async def get_decision(job_id: str):
    """Credit committee decision and loan structure."""
    mem = _job_store.get(job_id, {})
    if mem.get("decision"):
        return {
            "job_id": job_id,
            "decision": mem.get("decision"),
            "composite_score": mem.get("composite_score"),
            "credit_grade": mem.get("credit_grade"),
            "loan_structure": mem.get("loan_structure"),
            "conditions": mem.get("conditions"),
            "hard_blocks": mem.get("hard_blocks"),
            "reasons": mem.get("reasons"),
            "confidence": mem.get("confidence"),
        }
    raise HTTPException(404, f"Decision not available for job {job_id}.")


# ─── CAM ──────────────────────────────────────────────────────────────────────

@app.get("/api/cam/{job_id}")
async def get_cam(job_id: str, format: str = "json"):
    """
    Get the Credit Appraisal Memorandum.
    ?format=json | docx | pdf
    """
    # Try memory first
    mem = _job_store.get(job_id, {})
    cam = mem.get("cam")

    if cam is None:
        cam = await get_cam_report(job_id)

    if cam is None:
        raise HTTPException(404, f"CAM not found for job {job_id}.")

    if format == "json":
        return cam

    if format == "docx":
        try:
            from cam.report_exporter import export_to_docx_bytes
            data = export_to_docx_bytes(cam)
            return StreamingResponse(
                io.BytesIO(data),
                media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                headers={"Content-Disposition": f"attachment; filename=CAM_{job_id}.docx"},
            )
        except Exception as e:
            raise HTTPException(500, f"DOCX export failed: {e}")

    if format == "pdf":
        try:
            from cam.report_exporter import export_to_pdf_bytes
            data = export_to_pdf_bytes(cam)
            return StreamingResponse(
                io.BytesIO(data),
                media_type="application/pdf",
                headers={"Content-Disposition": f"attachment; filename=CAM_{job_id}.pdf"},
            )
        except Exception as e:
            raise HTTPException(500, f"PDF export failed: {e}")

    raise HTTPException(400, "Invalid format. Use json, docx, or pdf.")


# ─── Evidence Graph ───────────────────────────────────────────────────────────

@app.get("/api/evidence/{job_id}")
async def get_evidence_graph(job_id: str):
    """Evidence graph (nodes + edges) for D3 visualisation."""
    mem = _job_store.get(job_id, {})
    graph = mem.get("evidence_graph")
    if graph is None:
        graph = await get_evidence(job_id)
    if graph is None:
        raise HTTPException(404, f"Evidence graph not found for job {job_id}.")
    return graph


# ─── Demo ─────────────────────────────────────────────────────────────────────

@app.post("/api/demo/load-sample")
async def load_sample(background_tasks: BackgroundTasks):
    """Load the built-in demo company and run a full analysis."""
    sample_path = os.path.join(os.path.dirname(__file__), "sample_data", "company_profile.json")
    if not os.path.exists(sample_path):
        raise HTTPException(404, "Sample data not found.")

    with open(sample_path) as f:
        payload = json.load(f)

    # Load sample CSVs
    gst_path = os.path.join(os.path.dirname(__file__), "sample_data", "gst_data.csv")
    bank_path = os.path.join(os.path.dirname(__file__), "sample_data", "bank_statements.csv")
    tx_path = os.path.join(os.path.dirname(__file__), "sample_data", "transaction_network.csv")

    if os.path.exists(gst_path):
        gst_df, _ = ingest_gst_csv(gst_path)
        payload["gst_data"] = gst_df.to_dict(orient="records")
    if os.path.exists(bank_path):
        bank_df, _ = ingest_bank_statement_csv(bank_path)
        payload["bank_data"] = bank_df.to_dict(orient="records")
    if os.path.exists(tx_path):
        tx_df, _ = ingest_transaction_csv(tx_path)
        payload["transactions"] = tx_df.to_dict(orient="records")

    job_id = str(uuid.uuid4())
    _job_store[job_id] = {"job_id": job_id, "status": "PENDING"}
    background_tasks.add_task(_analysis_task, job_id, payload)
    return {
        "job_id": job_id,
        "status": "PENDING",
        "message": "Demo analysis started. Poll /api/status/{job_id}.",
        "company": payload.get("company_name"),
    }


# ─── Helpers ──────────────────────────────────────────────────────────────────

async def _merge_uploaded_files(session_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Parse uploaded files and merge extracted data into payload."""
    session_dir = os.path.join(UPLOAD_DIR, session_id)
    if not os.path.isdir(session_dir):
        return payload

    for fname in os.listdir(session_dir):
        fpath = os.path.join(session_dir, fname)
        ext = os.path.splitext(fname)[1].lower()
        try:
            if ext == ".pdf":
                extracted = parse_pdf(fpath)
                # Merge only missing keys
                for k, v in extracted.items():
                    if k not in payload and v is not None:
                        payload[k] = v
                payload.setdefault("source_documents", []).append(fname)
            elif ext == ".csv":
                fname_lower = fname.lower()
                if "gst" in fname_lower:
                    df, _ = ingest_gst_csv(fpath)
                    payload["gst_data"] = df.to_dict(orient="records")
                elif "bank" in fname_lower or "statement" in fname_lower:
                    df, _ = ingest_bank_statement_csv(fpath)
                    payload["bank_data"] = df.to_dict(orient="records")
                elif "transaction" in fname_lower or "network" in fname_lower:
                    df, _ = ingest_transaction_csv(fpath)
                    payload["transactions"] = df.to_dict(orient="records")
        except Exception as e:
            logger.warning("Failed to parse %s: %s", fname, e)

    return payload


# ─── Entry point ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=API_HOST, port=API_PORT, reload=True)
