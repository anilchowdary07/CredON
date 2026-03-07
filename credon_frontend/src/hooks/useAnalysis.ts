/**
 * useAnalysis.ts – React hook for managing the full analysis lifecycle
 *
 * Flow:  idle → loading (start) → analyzing (polling) → done | error
 */
'use client';

import { useState, useRef, useCallback } from 'react';
import {
  api,
  AgentRow,
  CamReport,
  DecisionResult,
  EvidenceGraph,
  FullResult,
  SubScores,
} from '@/lib/api';

export type AnalysisStatus = 'idle' | 'loading' | 'analyzing' | 'done' | 'error';

export interface AnalysisData {
  jobId: string;
  companyName: string;
  subScores: SubScores;
  decision: DecisionResult;
  agents: AgentRow[];
  cam: CamReport;
  evidence: EvidenceGraph;
  result: FullResult;
}

export interface UseAnalysisReturn {
  status: AnalysisStatus;
  progress: string;
  data: AnalysisData | null;
  error: string | null;
  runDemo: () => Promise<void>;
  uploadAndAnalyze: (companyName: string, files: File[]) => Promise<void>;
  reset: () => void;
}

const POLL_INTERVAL_MS = 2000;
const MAX_POLLS = 120; // 4 minutes max

export function useAnalysis(): UseAnalysisReturn {
  const [status, setStatus] = useState<AnalysisStatus>('idle');
  const [progress, setProgress] = useState('');
  const [data, setData] = useState<AnalysisData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const stopPolling = () => {
    if (pollRef.current) {
      clearInterval(pollRef.current);
      pollRef.current = null;
    }
  };

  const fetchAllResults = useCallback(async (jobId: string, companyName: string) => {
    setProgress('Fetching results…');
    try {
      const [result, agents, decision, cam, evidence] = await Promise.allSettled([
        api.getResults(jobId),
        api.getAgents(jobId),
        api.getDecision(jobId),
        api.getCam(jobId),
        api.getEvidence(jobId),
      ]);

      const r = result.status === 'fulfilled' ? result.value : null;
      const a = agents.status === 'fulfilled' ? agents.value.agents : [];
      const d = decision.status === 'fulfilled' ? decision.value : null;
      const c = cam.status === 'fulfilled' ? cam.value : null;
      const e = evidence.status === 'fulfilled' ? evidence.value : null;

      setData({
        jobId,
        companyName,
        subScores: r?.sub_scores ?? ({} as SubScores),
        decision: d ?? ({} as DecisionResult),
        agents: a,
        cam: c ?? ({} as CamReport),
        evidence: e ?? ({ nodes: [], edges: [], summary: {} } as EvidenceGraph),
        result: r ?? ({} as FullResult),
      });
      setStatus('done');
      setProgress('');
    } catch (err) {
      setError(String(err));
      setStatus('error');
    }
  }, []);

  const startPolling = useCallback(
    (jobId: string, companyName: string) => {
      setStatus('analyzing');
      let polls = 0;
      pollRef.current = setInterval(async () => {
        polls++;
        if (polls > MAX_POLLS) {
          stopPolling();
          setError('Analysis timed out after 4 minutes.');
          setStatus('error');
          return;
        }
        try {
          const s = await api.getStatus(jobId);
          setProgress(`Running agents… (${s.status})`);
          if (s.status === 'DONE') {
            stopPolling();
            await fetchAllResults(jobId, companyName);
          } else if (s.status === 'FAILED') {
            stopPolling();
            setError(s.error_message ?? 'Analysis failed on the server.');
            setStatus('error');
          }
        } catch {
          // Network blip – continue polling
        }
      }, POLL_INTERVAL_MS);
    },
    [fetchAllResults]
  );

  const runDemo = useCallback(async () => {
    try {
      setStatus('loading');
      setError(null);
      setProgress('Starting demo analysis…');
      const { job_id, company } = await api.loadDemo();
      setProgress('Demo job queued – running agents…');
      startPolling(job_id, company ?? 'ABC Steel Pvt Ltd');
    } catch (err) {
      setError(String(err));
      setStatus('error');
    }
  }, [startPolling]);

  const uploadAndAnalyze = useCallback(
    async (companyName: string, files: File[]) => {
      try {
        setStatus('loading');
        setError(null);
        setProgress('Uploading documents…');
        const { session_id } = await api.uploadFiles(companyName, files);
        setProgress('Triggering analysis…');
        const { job_id } = await api.triggerAnalysis({ company_name: companyName, session_id });
        setProgress('Analysis job queued – running agents…');
        startPolling(job_id, companyName);
      } catch (err) {
        setError(String(err));
        setStatus('error');
      }
    },
    [startPolling]
  );

  const reset = useCallback(() => {
    stopPolling();
    setStatus('idle');
    setProgress('');
    setData(null);
    setError(null);
  }, []);

  return { status, progress, data, error, runDemo, uploadAndAnalyze, reset };
}
