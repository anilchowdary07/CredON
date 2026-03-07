/**
 * api.ts – Typed API client for Intelli-Credit backend
 * Base URL defaults to http://localhost:8000 (set NEXT_PUBLIC_API_URL to override)
 */

/* eslint-disable @typescript-eslint/no-explicit-any */
declare const process: { env: Record<string, string | undefined> };
const BASE: string = process.env['NEXT_PUBLIC_API_URL'] ?? 'http://localhost:8000';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(init?.headers ?? {}) },
    ...init,
  });
  if (!res.ok) {
    const text = await res.text().catch(() => res.statusText);
    throw new Error(`[${res.status}] ${path}: ${text}`);
  }
  return res.json() as Promise<T>;
}

// ── Types ─────────────────────────────────────────────────────────────────────

export interface LoanStructure {
  requested_amount: number;
  recommended_limit: number;
  interest_rate_pct: number;
  base_rate_pct: number;
  risk_premium_pct: number;
  tenure_months: number;
  emi_estimate: number;
  credit_grade?: string;
}

export interface SubScores {
  financial_health: number;
  cash_flow: number;
  fraud_risk: number;   // higher = MORE fraud risk
  governance: number;
  legal: number;
  sector: number;
  operational: number;
}

export interface DecisionResult {
  job_id: string;
  decision: 'APPROVE' | 'REJECT' | 'CONDITIONAL_APPROVE';
  composite_score: number;
  credit_grade: string;
  loan_structure: LoanStructure;
  conditions: string[];
  hard_blocks: string[];
  reasons: string[];
  confidence: number;
}

export interface AgentRow {
  agent_name: string;
  score: number;
  risk_level: string;
  risk_flags: string[];
  key_findings: string[];
  confidence: number;
}

export interface CamSection {
  heading: string;
  content: string;
}

export interface CamReport {
  title: string;
  reference: string;
  date: string;
  company: string;
  decision: string;
  composite_score: number;
  sections: CamSection[];
}

export interface GraphNode {
  id: string;
  label: string;
  type: 'source' | 'finding' | 'risk' | 'agent' | 'decision';
  metadata?: Record<string, unknown>;
}

export interface GraphEdge {
  source: string;
  target: string;
  label?: string;
  weight?: number;
}

export interface EvidenceGraph {
  nodes: GraphNode[];
  edges: GraphEdge[];
  summary: Record<string, unknown>;
}

export interface JobStatus {
  job_id: string;
  status: 'PENDING' | 'RUNNING' | 'DONE' | 'FAILED' | 'NOT_FOUND';
  company_name?: string;
  decision?: string;
  composite_score?: number;
  error_message?: string;
}

export interface FullResult {
  job_id: string;
  company_name: string;
  status: string;
  decision: string;
  composite_score: number;
  credit_grade: string;
  sub_scores: SubScores;
  loan_structure: LoanStructure;
  conditions: string[];
  all_risk_flags: string[];
  hard_blocks: string[];
  reasons: string[];
  confidence: number;
}

export interface DemoStart {
  job_id: string;
  status: string;
  company: string;
  message: string;
}

// ── API Functions ──────────────────────────────────────────────────────────────

export const api = {
  /** Trigger the built-in demo analysis (ABC Steel Pvt Ltd) */
  loadDemo(): Promise<DemoStart> {
    return request('/api/demo/load-sample', { method: 'POST' });
  },

  /** Upload files and get a session_id */
  async uploadFiles(companyName: string, files: File[]): Promise<{ session_id: string }> {
    const form = new FormData();
    form.append('company_name', companyName);
    files.forEach(f => form.append('files', f));
    const res = await fetch(`${BASE}/api/upload`, { method: 'POST', body: form });
    if (!res.ok) throw new Error(`Upload failed: ${res.statusText}`);
    return res.json();
  },

  /** Trigger analysis with a payload (can include session_id) */
  triggerAnalysis(payload: Record<string, unknown>): Promise<{ job_id: string; status: string }> {
    return request('/api/analyze', { method: 'POST', body: JSON.stringify(payload) });
  },

  /** Poll job status */
  getStatus(jobId: string): Promise<JobStatus> {
    return request(`/api/status/${jobId}`);
  },

  /** Get full results once job is DONE */
  getResults(jobId: string): Promise<FullResult> {
    return request(`/api/results/${jobId}`);
  },

  /** Get per-agent scores and findings */
  getAgents(jobId: string): Promise<{ job_id: string; agents: AgentRow[] }> {
    return request(`/api/agents/${jobId}`);
  },

  /** Get credit committee decision */
  getDecision(jobId: string): Promise<DecisionResult> {
    return request(`/api/decision/${jobId}`);
  },

  /** Get CAM report as JSON */
  getCam(jobId: string): Promise<CamReport> {
    return request(`/api/cam/${jobId}?format=json`);
  },

  /** Get evidence graph */
  getEvidence(jobId: string): Promise<EvidenceGraph> {
    return request(`/api/evidence/${jobId}`);
  },

  /** Download CAM as DOCX */
  getCamDocxUrl(jobId: string): string {
    return `${BASE}/api/cam/${jobId}?format=docx`;
  },

  /** Download CAM as PDF */
  getCamPdfUrl(jobId: string): string {
    return `${BASE}/api/cam/${jobId}?format=pdf`;
  },

  /** Health check */
  health(): Promise<{ status: string }> {
    return request('/api/health');
  },
};
