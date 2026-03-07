'use client';

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Search, 
  TrendingUp, 
  ShieldCheck, 
  Scale, 
  MessageSquare, 
  CheckCircle2, 
  AlertCircle,
  Clock,
  ChevronDown,
  ChevronUp,
  BrainCircuit
} from 'lucide-react';
import { cn } from '@/lib/utils';

const agents = [
    {
      id: 'research',
      name: 'Research Agent',
      icon: Search,
      color: 'sky',
      score: 95,
      summary: 'Analyzed 15k+ market data points and news articles. Market sentiment is highly positive.',
      findings: [
        { id: 1, text: 'Industry average growth outperformed by 12%', status: 'positive' },
        { id: 2, text: 'Stable leadership with 15+ years experience', status: 'positive' },
        { id: 3, text: 'Minor regulatory headwinds in EU market', status: 'neutral' },
      ],
      fullReport: 'The research agent conducted a comprehensive analysis of the company\'s market position and external perception. Sentiment analysis of public records, social media, and industry publications indicate a strong brand reputation. Recent product launches have been well-received, and the competitive landscape suggests significant room for further expansion. Key risks identified include potential data privacy regulations in international markets, but the company has proactive compliance measures in place.'
    },
  {
    id: 'financial',
    name: 'Financial Analyst',
    icon: TrendingUp,
    color: 'emerald',
    score: 88,
    summary: 'Balance sheet shows strong liquidity. Debt-to-equity ratio is well within safe margins.',
    findings: [
      { id: 1, text: 'Revenue CAGR of 28.4% over 3 years', status: 'positive' },
      { id: 2, text: 'Cash reserves exceed 24 months of runway', status: 'positive' },
      { id: 3, text: 'Slightly higher customer acquisition cost', status: 'neutral' },
    ],
    fullReport: 'Our financial model indicates strong solvency and liquidity ratios. The current ratio stands at 2.4, well above the industry benchmark. EBITDA margins have expanded by 400 basis points year-over-year, driven by operational efficiencies and reduced overhead. The loan request of $2.5M is conservative given the projected cash flows. We recommend a staggered disbursement schedule to align with major R&D milestones.'
  },
  {
    id: 'risk',
    name: 'Risk Officer',
    icon: ShieldCheck,
    color: 'rose',
    score: 92,
    summary: 'Minimal litigation risk. Operational risk mitigated by robust internal controls.',
    findings: [
      { id: 1, text: 'Zero significant legal disputes pending', status: 'positive' },
      { id: 2, text: 'Risk mitigation policies are AAA-rated', status: 'positive' },
      { id: 3, text: 'Supply chain concentration risk in Asia', status: 'warning' },
    ],
    fullReport: 'Risk assessment focused on both internal operational stability and external macroeconomic threats. The company\'s internal governance framework is exemplary, with clear separation of duties and regular auditing. We identified a single point of failure in the supply chain for specialized chips, but the company has already started diversifying its vendor base. Cybersecurity measures are top-tier, with recent penetration tests yielding no critical vulnerabilities.'
  },
  {
    id: 'committee',
    name: 'Credit Committee',
    icon: Scale,
    color: 'amber',
    score: 98,
    summary: 'Unanimous approval recommendation based on comprehensive agent alignment.',
    findings: [
      { id: 1, text: 'Strategic alignment with bank portfolio', status: 'positive' },
      { id: 2, text: 'Collateral coverage exceeds 150%', status: 'positive' },
      { id: 3, text: 'Strong personal guarantees from founders', status: 'positive' },
    ],
    fullReport: 'The Credit Committee has reviewed all preceding agent reports and confirms high confidence in the creditworthiness of Intelli-Corp. The proposed loan will facilitate strategic expansion that significantly increases the value of our security interest. We recommend moving forward with the standard interest rate of 6.5%, given the low risk profile and high strategic value of the partnership.'
  }
];

export function AgentReportsView() {
  const [expandedAgent, setExpandedAgent] = useState<string | null>(null);

  return (
    <div className="space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-700">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-200 pb-8">
        <div>
           <h2 className="text-3xl font-black text-slate-900 flex items-center gap-3 tracking-tight">
              <BrainCircuit className="text-sky-600" />
              Agent Intelligence
           </h2>
           <p className="text-slate-500 font-medium">Synthesized analysis from our autonomous credit agents.</p>
        </div>
        <div className="flex items-center gap-2 bg-sky-50 px-4 py-2 rounded-2xl border border-sky-100">
           <Clock size={16} className="text-sky-600" />
           <span className="text-xs font-bold text-sky-700 uppercase tracking-widest">Last updated 12m ago</span>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {agents.map((agent, i) => (
          <motion.div
            key={agent.id}
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: i * 0.1 }}
            className={cn(
              "bg-white rounded-[2.5rem] border border-slate-200 p-8 shadow-sm hover:shadow-xl transition-all relative overflow-hidden group",
              expandedAgent === agent.id ? "ring-2 ring-sky-500 border-transparent shadow-sky-100" : ""
            )}
          >
            <div className="absolute top-0 right-0 w-32 h-32 bg-slate-50 rounded-full translate-x-12 -translate-y-12 -z-10 opacity-50 group-hover:bg-sky-50 transition-colors"></div>
            
            <div className="flex items-start justify-between mb-6">
              <div className="flex items-center gap-4">
                <div className={cn(
                  "w-14 h-14 rounded-2xl flex items-center justify-center shadow-lg group-hover:rotate-6 transition-transform duration-500",
                  agent.color === 'sky' ? "bg-sky-600 shadow-sky-200" :
                  agent.color === 'emerald' ? "bg-emerald-600 shadow-emerald-200" :
                  agent.color === 'rose' ? "bg-rose-600 shadow-rose-200" :
                  "bg-amber-600 shadow-amber-200"
                )}>
                  <agent.icon className="text-white" size={28} />
                </div>
                <div>
                  <h3 className="text-xl font-black text-slate-900 tracking-tight">{agent.name}</h3>
                  <div className="flex items-center gap-2">
                    <div className="h-1.5 w-16 bg-slate-100 rounded-full overflow-hidden">
                       <motion.div 
                         initial={{ width: 0 }}
                         animate={{ width: `${agent.score}%` }}
                         className={cn(
                           "h-full",
                           agent.color === 'sky' ? "bg-sky-600" :
                           agent.color === 'emerald' ? "bg-emerald-600" :
                           agent.color === 'rose' ? "bg-rose-600" :
                           "bg-amber-600"
                         )}
                       />
                    </div>
                    <span className="text-[10px] font-black uppercase text-slate-400 tracking-widest">{agent.score}% Confidence</span>
                  </div>
                </div>
              </div>
              <button 
                onClick={() => setExpandedAgent(expandedAgent === agent.id ? null : agent.id)}
                className="p-3 bg-slate-50 hover:bg-sky-50 text-slate-400 hover:text-sky-600 rounded-2xl transition-all"
              >
                {expandedAgent === agent.id ? <ChevronUp size={24} /> : <ChevronDown size={24} />}
              </button>
            </div>

            <p className="text-slate-600 font-medium mb-8 leading-relaxed italic border-l-4 border-slate-100 pl-4 py-1">
              &quot;{agent.summary}&quot;
            </p>

            <div className="space-y-3 mb-8">
               {agent.findings.map(finding => (
                 <div key={finding.id} className="flex items-center gap-3 p-3 bg-slate-50/50 rounded-xl border border-slate-100">
                    {finding.status === 'positive' ? (
                      <CheckCircle2 size={18} className="text-emerald-500 shrink-0" />
                    ) : finding.status === 'warning' ? (
                      <AlertCircle size={18} className="text-rose-500 shrink-0" />
                    ) : (
                      <Clock size={18} className="text-amber-500 shrink-0" />
                    )}
                    <span className="text-sm font-bold text-slate-700 tracking-tight">{finding.text}</span>
                 </div>
               ))}
            </div>

            <AnimatePresence>
               {expandedAgent === agent.id && (
                   <motion.div
                     initial={{ height: 0, opacity: 0 }}
                     animate={{ height: 'auto', opacity: 1 }}
                     exit={{ height: 0, opacity: 0 }}
                     className="overflow-hidden border-t border-slate-100 pt-8"
                   >
                     <h4 className="text-xs font-black uppercase tracking-[0.2em] text-sky-600 mb-4">Detailed Technical Report</h4>
                     <p className="text-slate-600 text-sm leading-relaxed font-medium bg-slate-50 p-6 rounded-3xl border border-slate-100 shadow-inner">
                        {agent.fullReport}
                     </p>
                     <div className="mt-8 flex gap-4">
                        <button className="flex-1 bg-slate-900 text-white py-3 rounded-xl font-bold text-xs uppercase tracking-widest hover:bg-sky-600 transition-colors">Download PDF</button>
                        <button className="flex-1 bg-white border border-slate-200 text-slate-900 py-3 rounded-xl font-bold text-xs uppercase tracking-widest hover:border-sky-600 transition-colors">Verify Source</button>
                     </div>
                   </motion.div>
                 )}
              </AnimatePresence>
            </motion.div>
          ))}
        </div>
        
        <div className="bg-sky-600 rounded-[3rem] p-10 text-white flex flex-col md:flex-row items-center justify-between gap-8 shadow-2xl shadow-sky-200">
           <div className="flex items-center gap-6">
              <div className="w-16 h-16 bg-white/10 backdrop-blur-md rounded-2xl flex items-center justify-center border border-white/20 shadow-xl">
                 <MessageSquare size={32} />
              </div>
              <div>
                 <h3 className="text-2xl font-black tracking-tight mb-2">Multi-Agent Consensus</h3>
                 <p className="text-sky-100 font-medium">All agents have converged on a &quot;Low Risk&quot; profile for this entity.</p>
              </div>
           </div>
           <button className="bg-white text-sky-600 px-8 py-4 rounded-[2rem] font-black text-sm uppercase tracking-widest shadow-xl hover:scale-105 transition-all">Execute Consensus Protocol</button>
        </div>
    </div>
  );
}
