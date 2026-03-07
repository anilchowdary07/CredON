# CredON — AI-Powered Corporate Credit Appraisal System

> **Multi-agent intelligence for enterprise lending decisions.** CredON automates the end-to-end credit appraisal workflow — from document ingestion to Credit Appraisal Memo (CAM) generation — using a swarm of specialised AI agents, a FastAPI backend, and a Next.js dashboard.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Architecture](#2-architecture)
3. [What Has Been Built](#3-what-has-been-built)
4. [What Needs To Be Done](#4-what-needs-to-be-done)
5. [Repository Structure](#5-repository-structure)
6. [Quick Start — Backend](#6-quick-start--backend)
7. [Quick Start — Frontend](#7-quick-start--frontend)
8. [API Reference](#8-api-reference)
9. [Agent Roster](#9-agent-roster)
10. [Environment Variables](#10-environment-variables)
11. [Sample Data](#11-sample-data)

---

## 1. Project Overview

CredON is a full-stack credit intelligence platform that replaces manual loan appraisal with an automated multi-agent pipeline. A credit analyst uploads company documents (PDFs, GST returns, bank statements, financial statements), and within minutes receives:

- A composite credit score (0–100) across 7 risk dimensions
- A structured loan recommendation (amount, rate, tenure, EMI)
- An approve / reject / conditional decision with reasons
- A fully-written Credit Appraisal Memo (CAM) exportable as PDF or DOCX
- A visual evidence graph showing circular trade patterns and related entities

The system is designed for Indian SME lending but is sector-agnostic.

---

## 2. Architecture

```
┌─────────────────────────────────────────────────────┐
│                  Next.js Frontend                   │
│  Dashboard · Risk Radar · Agent Reports · CAM View  │
│              (credon_frontend/)                     │
└──────────────────────┬──────────────────────────────┘
                       │ REST API (JSON)
                       ▼
┌─────────────────────────────────────────────────────┐
│              FastAPI Backend (:8000)                │
│   /api/upload  /api/analyze  /api/results           │
│   /api/agents  /api/decision  /api/cam  /api/status │
│   /api/demo/load-sample  /api/evidence              │
└──────────────────────┬──────────────────────────────┘
                       │
          ┌────────────┴────────────┐
          │   Agent Orchestrator   │
          │  (backend/orchestrator)│
          └────────────┬───────────┘
                       │  runs in parallel
    ┌──────────────────┼──────────────────┐
    │                  │                  │
    ▼                  ▼                  ▼
Financial          Fraud &           Legal &
Health Agent    Circular Trade    Governance
Cash Flow Agent    Agent          Sector Agent
                                 Operational
                                    Agent
```

Data flows: `ingest → normalize → parallel agent scoring → composite score → loan structuring → CAM generation`

---

## 3. What Has Been Built

### Backend (Python / FastAPI) — `backend/`

| Module | Files | Description |
|---|---|---|
| `ingest/` | 5 files | Document parsing: PDF, CSV, JSON, XLSX → normalized dict |
| `financial/` | 8 files | Financial health, ratio analysis, cash-flow scoring |
| `fraud/` | 7 files | Circular trade detection, GST mismatch, shell company flags |
| `governance/` | 5 files | Director checks, related-party analysis, ownership graph |
| `legal/` | 5 files | Litigation scan, MCA records, RBI defaulter lists |
| `sector/` | 4 files | Sector-specific risk benchmarks, market position |
| `operations/` | 4 files | Operational risk, supply chain, concentration risk |
| `agents/` | 7 files | One specialised agent per domain, LangChain-style tool calls |
| `orchestrator/` | 5 files | Parallel agent runner, result merger, CAM generator |
| `main.py` | 1 file | FastAPI app, all REST endpoints, CORS config |
| **Total** | **58 files** | |

**Key capabilities:**
- Async parallel execution of all agents with `asyncio.gather()`
- Job queue with in-memory status tracking (PENDING → RUNNING → DONE/FAILED)
- CAM generation as structured JSON, DOCX, and PDF
- Demo mode: pre-loaded "ABC Steel Pvt Ltd" dataset (no upload required)
- `LLM_ENABLED=false` flag: system runs fully without Ollama/LLM
- CORS configured for `localhost:3000` and `localhost:3001`

### Frontend (Next.js 15) — `credon_frontend/`

| File | Description |
|---|---|
| `src/lib/api.ts` | Typed API client for all backend endpoints |
| `src/hooks/useAnalysis.ts` | React hook: job lifecycle, polling, result aggregation |
| `src/components/dashboard/UploadModal.tsx` | Analysis trigger modal (demo + file upload modes) |
| `src/app/page.tsx` | Main dashboard wired to live backend data |
| `src/components/dashboard/RiskRadar.tsx` | Radar chart accepting real `SubScores` |
| `src/components/dashboard/AgentReports.tsx` | Agent findings from real `AgentRow[]` |
| `src/components/dashboard/DecisionPanel.tsx` | Loan decision from real `DecisionResult` |
| `src/components/dashboard/EvidenceViewer.tsx` | Evidence list from real `EvidenceGraph` |
| `src/components/dashboard/CamReportView.tsx` | Real CAM sections + PDF/DOCX download links |
| `src/components/dashboard/CircularTradeGraph.tsx` | D3 force graph (hardcoded, see §4) |

**Frontend tech stack:** Next.js 15, React 19, TypeScript, Tailwind CSS v4, D3.js v7, Chart.js, Recharts, Framer Motion v12, Sonner, Lucide React, next-themes.

---

## 4. What Needs To Be Done

### High Priority

- [ ] **`CircularTradeGraph` live data** — `src/components/dashboard/CircularTradeGraph.tsx` currently renders hardcoded D3 nodes. It needs an `evidenceData?: EvidenceGraph` prop to map backend `nodes[]` and `edges[]` into D3 force-simulation format.
- [ ] **Database persistence** — The backend stores jobs in an in-memory dict (`JOB_STORE`). For production, replace with Redis or PostgreSQL so jobs survive process restarts. See `backend/main.py`.
- [ ] **LLM integration** — Set `LLM_ENABLED=true` in `.env` and configure `OLLAMA_BASE_URL` to enable LLM-written CAM narratives. Currently the system uses rule-based text generation.
- [ ] **Authentication** — No auth exists. Add JWT or session-based auth before any network exposure.

### Medium Priority

- [ ] **File storage** — Uploaded files are saved to `/tmp` (local disk). For multi-instance deployments, use S3 or GCS.
- [ ] **`AgentReportsView.tsx` wiring** — The "Agent Intelligence" tab renders a static view. Wire it to live `agentData` from `useAnalysis`.
- [ ] **`CompanyAnalysisView.tsx` wiring** — The "Financial Intelligence" tab is a static placeholder. Populate from backend `FullResult`.
- [ ] **`RiskGraphView.tsx` wiring** — The "Risk Graph" tab is a static placeholder. Bind to `EvidenceGraph` for full interactive D3 view.
- [ ] **`EvidenceExplorerView.tsx` wiring** — The "Audit Trail" tab is static. Connect to live evidence nodes.
- [ ] **Real-time streaming** — Replace polling (`setInterval`) with server-sent events (SSE) or WebSocket for faster status updates.

### Low Priority

- [ ] **CAM DOCX download** — The `api.getCamDocxUrl(jobId)` function is wired; the backend endpoint needs to be verified with `python-docx` generating a proper `.docx` file.
- [ ] **PDF export via Puppeteer** — Add a Next.js API route that renders the CAM view to PDF client-side for a richer format.
- [ ] **Multi-language support** — Backend currently outputs English-only CAM text.
- [ ] **Unit tests** — No test suite exists. Add `pytest` for backend modules and `vitest`/Jest for frontend hooks.
- [ ] **Docker Compose** — Containerise backend + frontend for one-command startup.

---

## 5. Repository Structure

```
intelli_credit/
├── backend/                    # FastAPI backend
│   ├── main.py                 # API entrypoint
│   ├── ingest/                 # Document parsers
│   ├── financial/              # Financial scoring agents
│   ├── fraud/                  # Fraud & trade-graph agents
│   ├── governance/             # Governance checks
│   ├── legal/                  # Legal & compliance
│   ├── sector/                 # Sector analysis
│   ├── operations/             # Operational risk
│   ├── agents/                 # High-level agent wrappers
│   ├── orchestrator/           # Parallel runner & CAM generator
│   ├── sample_data/            # Demo company dataset
│   └── requirements.txt
│
└── credon_frontend/            # Next.js 15 dashboard
    ├── src/
    │   ├── app/                # Next.js App Router
    │   ├── components/
    │   │   ├── dashboard/      # All dashboard UI components
    │   │   └── ui/             # shadcn/ui primitives
    │   ├── hooks/              # useAnalysis polling hook
    │   └── lib/                # api.ts typed client
    ├── .env.local.example      # Environment variable template
    └── package.json
```

---

## 6. Quick Start — Backend

```bash
# 1. Create and activate a virtual environment
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment (optional)
cp .env.example .env              # or create manually
# LLM_ENABLED=false               # set true to use Ollama
# OLLAMA_BASE_URL=http://localhost:11434

# 4. Start the API server
uvicorn main:app --reload --port 8000

# The server is now running at http://localhost:8000
# Interactive docs: http://localhost:8000/docs
```

**Health check:** `GET http://localhost:8000/health` → `{"status": "ok"}`

---

## 7. Quick Start — Frontend

```bash
# 1. Install dependencies
cd credon_frontend
npm install

# 2. Set the backend URL
cp .env.local.example .env.local
# Edit .env.local — set NEXT_PUBLIC_API_URL=http://localhost:8000

# 3. Start the dev server
npm run dev

# Open http://localhost:3000
```

**To run a demo analysis:**
1. Click **Run Deep Scan** on the dashboard
2. Click **Load Demo — ABC Steel Pvt Ltd**
3. The system will poll for ~10–30 seconds and populate all panels with live results

---

## 8. API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Server health check |
| `POST` | `/api/demo/load-sample` | Load the built-in demo company |
| `POST` | `/api/upload` | Upload company documents (multipart/form-data) |
| `POST` | `/api/analyze` | Trigger analysis for a session |
| `GET` | `/api/status/{job_id}` | Poll job status (PENDING/RUNNING/DONE/FAILED) |
| `GET` | `/api/results/{job_id}` | Full result with composite score & sub-scores |
| `GET` | `/api/agents/{job_id}` | Per-agent findings |
| `GET` | `/api/decision/{job_id}` | Loan decision + structure |
| `GET` | `/api/cam/{job_id}` | CAM report (JSON format) |
| `GET` | `/api/cam/{job_id}?format=docx` | CAM as DOCX download |
| `GET` | `/api/cam/{job_id}?format=pdf` | CAM as PDF download |
| `GET` | `/api/evidence/{job_id}` | Evidence graph (nodes + edges) |

---

## 9. Agent Roster

| Agent | Sub-score | Key Checks |
|---|---|---|
| `financial_health_agent` | `financial_health` | Ratios, leverage, liquidity |
| `cashflow_agent` | `cash_flow` | OCF trend, DSCR, burn rate |
| `fraud_agent` | `fraud_risk` | Circular trades, GST mismatch, shell entities |
| `governance_agent` | `governance` | Director history, related-party loans |
| `legal_agent` | `legal` | Litigation, MCA pending, RBI defaulter |
| `sector_agent` | `sector` | Sector outlook, peer comparison |
| `operational_agent` | `operational` | Supply chain, customer concentration |

The **orchestrator** runs all agents in parallel, merges scores with configurable weights, and produces the final composite score and decision.

---

## 10. Environment Variables

### Backend (`backend/.env`)

| Variable | Default | Description |
|---|---|---|
| `LLM_ENABLED` | `false` | Enable Ollama LLM for narrative generation |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama API endpoint |
| `OLLAMA_MODEL` | `llama3` | Model name |
| `MAX_WORKERS` | `4` | Agent thread pool size |
| `UPLOAD_DIR` | `/tmp/credon_uploads` | Document storage path |

### Frontend (`credon_frontend/.env.local`)

| Variable | Default | Description |
|---|---|---|
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | Backend API base URL |

---

## 11. Sample Data

The demo dataset (`backend/sample_data/`) includes:

- **Company:** ABC Steel Pvt Ltd (Indian steel manufacturer)
- **Documents:** Simulated balance sheet, P&L, GST returns, bank statement, director KYC, trade transactions
- **Expected result:** Composite score ~62/100, conditional approval, ₹5 Cr credit limit
- **Known flags:** Minor circular trade pattern with 2 related entities, sector headwinds in Q4

Load it via `POST /api/demo/load-sample` or by clicking **Load Demo** in the dashboard.

---

*Built with FastAPI · Next.js 15 · React 19 · LangChain · D3.js · Chart.js · Framer Motion*

