'use client';

import React, { useState } from 'react';
import { 
  FileText, 
  ChevronDown, 
  ChevronUp, 
  CheckCircle2, 
  AlertCircle,
  Search,
  PieChart,
  ShieldCheck,
  Briefcase,
  Users
} from 'lucide-react';
import { cn } from '@/lib/utils';
import { motion, AnimatePresence } from 'framer-motion';
import { AgentRow } from '@/lib/api';

const AGENT_DISPLAY_NAMES: Record<string, string> = {
  financial_health_agent: 'Financial Health Agent',
  cashflow_agent: 'Cash Flow Agent',
  fraud_agent: 'Fraud Detection Agent',
  governance_agent: 'Governance Agent',
  legal_agent: 'Legal Compliance Agent',
  sector_agent: 'Sector Analysis Agent',
  operational_agent: 'Operational Agent',
};

const DEFAULT_AGENTS = [
  {
    id: 'research',
    name: 'Research Agent',
    icon: Search,
    summary: 'Analyzes market position and industry trends.',
    findings: [
      'Market leader in specialized electronic components.',
      'Stable demand from automotive sector.',
      'Potential supply chain risks from regional instability.'
    ],
    confidence: 94,
    color: 'sky'
  },
  {
    id: 'financial',
    name: 'Financial Analyst Agent',
    icon: PieChart,
    summary: 'Deep dive into balance sheets and cash flow.',
    findings: [
      'Healthy debt-to-equity ratio of 0.35.',
      'Positive operating cash flow for 12 consecutive quarters.',
      'Revenue growth CAGR of 15% over 3 years.'
    ],
    confidence: 98,
    color: 'emerald'
  },
  {
    id: 'risk',
    name: 'Risk Officer Agent',
    icon: ShieldCheck,
    summary: 'Evaluates compliance and operational hazards.',
    findings: [
      'Full compliance with local tax regulations.',
      'Low litigation risk profile.',
      'Strong internal audit controls in place.'
    ],
    confidence: 92,
    color: 'teal'
  },
  {
    id: 'committee',
    name: 'Credit Committee Agent',
    icon: Users,
    summary: 'Final oversight and recommendation synthesis.',
    findings: [
      'Business model demonstrates strong resilience.',
      'Management team has a track record of performance.',
      'Loan request is within reasonable repayment capacity.'
    ],
    confidence: 96,
    color: 'sky'
  }
];

type DisplayAgent = typeof DEFAULT_AGENTS[0];

function toDisplayAgent(row: AgentRow, idx: number): DisplayAgent {
  const colors = ['sky', 'emerald', 'teal', 'sky'];
  const icons = [PieChart, ShieldCheck, Search, Briefcase, Users, Search, PieChart];
  return {
    id: row.agent_name,
    name: AGENT_DISPLAY_NAMES[row.agent_name] ?? row.agent_name.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase()),
    icon: icons[idx % icons.length],
    summary: `Score: ${row.score}/100 · Risk: ${row.risk_level} · Confidence: ${Math.round(row.confidence)}%`,
    findings: row.key_findings.length > 0 ? row.key_findings.slice(0, 3) : ['No findings available.'],
    confidence: Math.round(row.confidence),
    color: colors[idx % colors.length],
  };
}

export function AgentReportCard({ agent }: { agent: DisplayAgent }) {
  const [expanded, setExpanded] = useState(false);

  return (
      <div className={cn(
        "border border-slate-200 dark:border-slate-800 rounded-3xl overflow-hidden bg-white dark:bg-slate-900 transition-all duration-300",
        expanded ? "shadow-2xl shadow-sky-100/50 dark:shadow-none ring-2 ring-sky-500/10 dark:ring-sky-500/20" : "shadow-md shadow-slate-100 dark:shadow-none hover:shadow-xl hover:shadow-slate-200 dark:hover:shadow-slate-800 hover:border-slate-300 dark:hover:border-slate-700"
      )}>
        <div 
          className="p-6 cursor-pointer flex items-center justify-between group"
          onClick={() => setExpanded(!expanded)}
        >
          <div className="flex items-center gap-5">
             <div className={cn(
               "w-14 h-14 rounded-2xl flex items-center justify-center transition-transform group-hover:scale-110 duration-500 shadow-lg shadow-sky-100 dark:shadow-none border border-sky-50 dark:border-sky-900/50",
               agent.color === 'sky' ? "bg-sky-50 dark:bg-sky-900/30 text-sky-600 dark:text-sky-400" : 
               agent.color === 'emerald' ? "bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400" :
               "bg-teal-50 dark:bg-teal-900/30 text-teal-600 dark:text-teal-400"
             )}>
               <agent.icon size={28} />
             </div>
             <div className="min-w-0">
                <h3 className="text-xl font-black text-slate-800 dark:text-slate-200 tracking-tight leading-none mb-2">{agent.name}</h3>
                <p className="text-sm font-medium text-slate-500 dark:text-slate-400 truncate max-w-md">{agent.summary}</p>
             </div>
          </div>

        <div className="flex items-center gap-6 shrink-0">
           <div className="flex flex-col items-end hidden sm:flex">
              <span className="text-[10px] font-black text-slate-400 dark:text-slate-500 uppercase tracking-widest mb-1">Confidence</span>
              <div className="flex items-center gap-2">
                 <div className="h-2 w-20 bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden">
                    <motion.div 
                      initial={{ width: 0 }}
                      animate={{ width: `${agent.confidence}%` }}
                      className={cn("h-full", 
                        agent.color === 'sky' ? "bg-sky-500" : 
                        agent.color === 'emerald' ? "bg-emerald-500" :
                        "bg-teal-500"
                      )}
                    />
                 </div>
                 <span className="text-sm font-black text-slate-800 dark:text-slate-200">{agent.confidence}%</span>
              </div>
           </div>
           <div className="w-10 h-10 rounded-xl bg-slate-50 dark:bg-slate-800 flex items-center justify-center text-slate-400 dark:text-slate-500 group-hover:bg-slate-100 dark:group-hover:bg-slate-700 group-hover:text-slate-600 dark:group-hover:text-slate-300 transition-all">
              {expanded ? <ChevronUp size={22} /> : <ChevronDown size={22} />}
           </div>
        </div>
      </div>

      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="overflow-hidden border-t border-slate-100 dark:border-slate-800"
          >
            <div className="p-8 space-y-6 bg-slate-50/30 dark:bg-slate-800/20">
               <div>
                  <h4 className="text-xs font-black text-slate-400 dark:text-slate-500 uppercase tracking-[0.2em] mb-4">Key Insights</h4>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                    {agent.findings.map((finding, idx) => (
                      <div key={idx} className="flex gap-3 bg-white dark:bg-slate-900 p-5 rounded-2xl border border-slate-100 dark:border-slate-800 shadow-sm hover:shadow-md transition-shadow">
                        <CheckCircle2 size={20} className="text-emerald-500 shrink-0 mt-0.5" />
                        <p className="text-sm font-medium text-slate-700 dark:text-slate-300 leading-relaxed">{finding}</p>
                      </div>
                    ))}
                  </div>
               </div>

                 <div className="flex items-center gap-4 bg-sky-50/50 dark:bg-sky-900/20 p-4 rounded-2xl border border-sky-100/50 dark:border-sky-800/50">
                    <div className="w-10 h-10 rounded-xl bg-sky-600 flex items-center justify-center text-white shrink-0">
                       <AlertCircle size={20} />
                    </div>
                    <div>
                      <span className="text-xs font-black text-sky-700 dark:text-sky-300 uppercase tracking-widest mb-0.5 block">Recommendation Status</span>
                      <p className="text-sm font-bold text-sky-900 dark:text-sky-200 tracking-tight">Agent recommends proceeding with moderate credit limit exposure.</p>
                    </div>
                 </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

export function AgentReports({ agentData }: { agentData?: AgentRow[] }) {
  const displayAgents: DisplayAgent[] = agentData && agentData.length > 0
    ? agentData.map(toDisplayAgent)
    : DEFAULT_AGENTS;
  return (
    <div className="space-y-8">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
         <div className="space-y-1">
            <h2 className="text-3xl font-black text-slate-900 dark:text-white tracking-tight">Agent Intelligence</h2>
            <p className="text-slate-500 dark:text-slate-400 font-medium">Multi-agent analysis of company risk profile</p>
         </div>
         <div className="flex items-center gap-3">
            <button className="flex items-center gap-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 px-5 py-2.5 rounded-xl font-bold text-sm hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors shadow-sm">
               <FileText size={18} className="text-slate-400 dark:text-slate-500" />
               View Full Matrix
            </button>
         </div>
      </div>

      <div className="flex flex-col gap-5">
        {displayAgents.map((agent) => (
          <AgentReportCard key={agent.id} agent={agent} />
        ))}
      </div>
    </div>
  );
}
