'use client';

import React from 'react';
import { 
  ShieldCheck, 
  ArrowRight, 
  ChevronRight, 
  Download, 
  Printer, 
  CreditCard,
  Percent,
  CalendarCheck2,
  AlertCircle
} from 'lucide-react';
import { motion } from 'framer-motion';
import { DecisionResult } from '@/lib/api';

function formatCurrency(amount: number | undefined): string {
  if (!amount) return 'N/A';
  if (amount >= 10000000) return `₹${(amount / 10000000).toFixed(2)} Cr`;
  if (amount >= 100000) return `₹${(amount / 100000).toFixed(2)} L`;
  return `₹${amount.toLocaleString('en-IN')}`;
}

export function DecisionPanel({ decisionData }: { decisionData?: DecisionResult }) {
  const loanAmount = formatCurrency(decisionData?.loan_structure?.recommended_limit);
  const rate = decisionData?.loan_structure?.interest_rate_pct != null
    ? `${decisionData.loan_structure.interest_rate_pct.toFixed(2)}%`
    : '8.75%';
  const decisionLabel = decisionData?.decision ?? 'READY TO FUND';
  const primaryReason = decisionData?.reasons?.[0] ?? 'Company exhibits a highly resilient business model with diversified revenue streams and exceptional liquidity coverage ratios, mitigating sectoral volatility.';
  const approvedColor = decisionData?.decision === 'REJECT' ? 'bg-red-700' : 'bg-emerald-600';
  const statusText = decisionData
    ? decisionData.decision === 'APPROVE'
      ? 'APPROVED'
      : decisionData.decision === 'REJECT'
      ? 'REJECTED'
      : decisionData.decision
    : 'READY TO FUND';
  return (
    <motion.div 
      initial={{ opacity: 0, y: 30 }}
      whileInView={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.8 }}
      className="bg-white dark:bg-slate-900 border-2 border-slate-200 dark:border-slate-800 rounded-[3rem] p-12 flex flex-col md:flex-row gap-16 shadow-2xl shadow-sky-100 dark:shadow-none relative overflow-hidden group"
    >
      <div className="absolute top-0 right-0 w-[500px] h-[500px] bg-emerald-50 dark:bg-emerald-900/10 rounded-full translate-x-1/2 -translate-y-1/2 group-hover:bg-emerald-100 dark:group-hover:bg-emerald-900/20 transition-colors duration-500"></div>
      
      <div className="flex-1 space-y-10 z-10">
        <div className="space-y-4">
           <div className="flex items-center gap-3 bg-emerald-50 dark:bg-emerald-900/30 w-fit px-5 py-2.5 rounded-2xl border border-emerald-100 dark:border-emerald-800 text-emerald-600 dark:text-emerald-400 font-black text-xs uppercase tracking-[0.2em] shadow-sm shadow-emerald-50 dark:shadow-none">
             <ShieldCheck size={18} />
             <span>Risk Analysis Complete</span>
           </div>
           <h2 className="text-5xl font-black text-slate-900 dark:text-white tracking-tight leading-[1.1]">Credit Appraisal <br/><span className="text-sky-600 dark:text-sky-400">Final Decision</span></h2>
           <p className="text-slate-500 dark:text-slate-400 font-medium text-lg leading-relaxed max-w-xl">Based on comprehensive agent reports, financial health metrics, and circular trade analysis, the system recommends credit approval with specific terms.</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
           <div className="bg-slate-50 dark:bg-slate-800/50 p-8 rounded-3xl border border-slate-100 dark:border-slate-700 group/item hover:border-emerald-300 dark:hover:border-emerald-500 hover:shadow-xl transition-all duration-300">
              <div className="w-12 h-12 bg-white dark:bg-slate-900 rounded-2xl flex items-center justify-center text-emerald-600 dark:text-emerald-400 mb-6 border border-emerald-50 dark:border-emerald-900 shadow-sm shadow-emerald-50 group-hover/item:rotate-12 transition-transform">
                 <CreditCard size={24} />
              </div>
              <div className="text-xs font-black text-slate-400 dark:text-slate-500 uppercase tracking-widest mb-2">Recommended Limit</div>
              <div className="text-4xl font-black text-slate-900 dark:text-white tracking-tighter">{loanAmount === 'N/A' ? '$2,500,000' : loanAmount}</div>
              <div className="text-xs font-bold text-emerald-600 dark:text-emerald-400 mt-2 flex items-center gap-1.5 uppercase tracking-widest">
                 <ArrowRight size={14} />
                 <span>High Confidence</span>
              </div>
           </div>
             <div className="bg-slate-50 dark:bg-slate-800/50 p-8 rounded-3xl border border-slate-100 dark:border-slate-700 group/item hover:border-sky-300 dark:hover:border-sky-500 hover:shadow-xl transition-all duration-300">
                <div className="w-12 h-12 bg-white dark:bg-slate-900 rounded-2xl flex items-center justify-center text-sky-600 dark:text-sky-400 mb-6 border border-sky-50 dark:border-sky-900 shadow-sm shadow-sky-50 group-hover/item:rotate-12 transition-transform">
                   <Percent size={24} />
                </div>
                <div className="text-xs font-black text-slate-400 dark:text-slate-500 uppercase tracking-widest mb-2">Annual Interest Rate</div>
                <div className="text-4xl font-black text-slate-900 dark:text-white tracking-tighter">{rate}</div>
                <div className="text-xs font-bold text-sky-600 dark:text-sky-400 mt-2 flex items-center gap-1.5 uppercase tracking-widest">
                   <ArrowRight size={14} />
                   <span>Competitive Term</span>
                </div>
             </div>
          </div>
  
          <div className="bg-sky-50/50 dark:bg-sky-900/20 p-8 rounded-3xl border border-sky-100/50 dark:border-sky-800/50 flex flex-col md:flex-row items-center gap-8">
             <div className="w-16 h-16 rounded-2xl bg-sky-600 flex items-center justify-center text-white shadow-xl shadow-sky-200 dark:shadow-none shrink-0">
                <AlertCircle size={32} />
             </div>
             <div>
                <h4 className="text-lg font-black text-sky-900 dark:text-sky-300 tracking-tight mb-1 leading-none">Primary Reason for Approval</h4>
                <p className="text-sky-700/80 dark:text-sky-400 font-medium leading-relaxed">{primaryReason}</p>
             </div>
          </div>
      </div>

      <div className="w-full md:w-96 flex flex-col gap-8 z-10">
        <div className={`bg-slate-900 dark:bg-slate-800 rounded-[2.5rem] p-10 text-white flex flex-col items-center justify-center text-center gap-6 shadow-2xl shadow-sky-200/50 dark:shadow-none relative group/btn overflow-hidden`}>
           <div className={`absolute inset-0 opacity-0 group-hover/btn:opacity-100 transition-opacity duration-500 ${approvedColor}`}></div>
           <div className="w-20 h-20 bg-white/10 rounded-full flex items-center justify-center mb-2 z-10">
              <CalendarCheck2 size={40} className="text-white" />
           </div>
           <div className="z-10">
              <div className="text-sm font-black uppercase tracking-[0.2em] mb-2 opacity-60">Status</div>
              <div className="text-4xl font-black tracking-tighter">{statusText}</div>
           </div>
           <button className="w-full bg-white text-slate-900 p-5 rounded-2xl font-black text-sm tracking-widest uppercase transition-all shadow-xl hover:scale-[1.05] z-10 flex items-center justify-center gap-3 group-hover/btn:bg-emerald-400 group-hover/btn:text-slate-900">
              Execute Loan
              <ChevronRight size={18} />
           </button>
        </div>

        <div className="flex flex-col gap-4">
           <button className="flex items-center justify-between bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 p-6 rounded-3xl hover:bg-slate-50 dark:hover:bg-slate-800 transition-all hover:border-slate-300 dark:hover:border-slate-700 group/s">
              <div className="flex items-center gap-4">
                 <div className="w-12 h-12 bg-slate-100 dark:bg-slate-800 rounded-2xl flex items-center justify-center text-slate-500 dark:text-slate-400 group-hover/s:bg-sky-600 group-hover/s:text-white transition-colors">
                    <Download size={22} />
                 </div>
                 <span className="font-black text-slate-800 dark:text-slate-200 tracking-tight">Export Analysis</span>
              </div>
              <ChevronRight size={20} className="text-slate-300 group-hover/s:text-sky-600 transition-colors" />
           </button>
           <button className="flex items-center justify-between bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 p-6 rounded-3xl hover:bg-slate-50 dark:hover:bg-slate-800 transition-all hover:border-slate-300 dark:hover:border-slate-700 group/s">
              <div className="flex items-center gap-4">
                 <div className="w-12 h-12 bg-slate-100 dark:bg-slate-800 rounded-2xl flex items-center justify-center text-slate-500 dark:text-slate-400 group-hover/s:bg-sky-600 group-hover/s:text-white transition-colors">
                    <Printer size={22} />
                 </div>
                 <span className="font-black text-slate-800 dark:text-slate-200 tracking-tight">Print Report</span>
              </div>
              <ChevronRight size={20} className="text-slate-300 group-hover/s:text-sky-600 transition-colors" />
           </button>
        </div>
      </div>
    </motion.div>
  );
}
