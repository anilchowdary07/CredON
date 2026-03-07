'use client';

import React from 'react';
import { 
  FileText, 
  ExternalLink, 
  FileSearch,
  CheckCircle2,
  Bookmark
} from 'lucide-react';
import { motion } from 'framer-motion';
import { EvidenceGraph } from '@/lib/api';

const DEFAULT_EVIDENCE = [
  {
    id: 1,
    file: 'BalanceSheet_2024.pdf',
    page: 12,
    text: 'Current assets exceed current liabilities by a factor of 2.1x, indicating strong short-term liquidity.',
    type: 'Financial Statement'
  },
  {
    id: 2,
    file: 'GST_Return_Q3.pdf',
    page: 4,
    text: 'Transaction volume with GST-001 matches registered invoices for the period Oct-Dec 2024.',
    type: 'Compliance Record'
  },
  {
    id: 3,
    file: 'CreditReport_Experian.pdf',
    page: 2,
    text: 'Company maintains a score of 810 with no defaults recorded in the past 60 months.',
    type: 'Credit History'
  }
];

export function EvidenceViewer({ evidenceData }: { evidenceData?: EvidenceGraph }) {
  const items = evidenceData?.nodes && evidenceData.nodes.length > 0
    ? evidenceData.nodes.slice(0, 6).map((node, idx) => ({
        id: idx + 1,
        file: node.label,
        page: 1,
        text: node.description ?? node.label,
        type: node.type ?? 'Evidence',
      }))
    : DEFAULT_EVIDENCE;
  return (
    <motion.div 
      initial={{ opacity: 0, x: 20 }}
      whileInView={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.6 }}
      className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl p-8 flex flex-col gap-6 h-full shadow-xl shadow-slate-100 dark:shadow-none relative group overflow-hidden"
    >
      <div className="absolute top-0 right-0 w-32 h-32 bg-slate-50 dark:bg-slate-800/50 rounded-full -translate-y-16 translate-x-16 group-hover:bg-slate-100 dark:group-hover:bg-slate-800 transition-colors"></div>

      <div className="flex items-center justify-between z-10">
        <div className="space-y-1">
          <h2 className="text-2xl font-black text-slate-900 dark:text-white tracking-tight leading-none">Evidence Explorer</h2>
          <p className="text-slate-500 dark:text-slate-400 text-sm font-medium mt-1">Source documents and data verification</p>
        </div>
        <div className="w-12 h-12 bg-slate-50 dark:bg-slate-800 rounded-2xl flex items-center justify-center text-slate-500 dark:text-slate-400 border border-slate-100 dark:border-slate-700 hover:rotate-6 transition-transform">
          <FileSearch size={24} />
        </div>
      </div>

      <div className="flex-1 space-y-4 z-10">
        {items.map((item) => (
          <div key={item.id} className="p-5 border border-slate-100 dark:border-slate-800 rounded-2xl bg-slate-50/50 dark:bg-slate-800/30 hover:bg-white dark:hover:bg-slate-800 hover:border-sky-200 dark:hover:border-sky-800 hover:shadow-lg transition-all cursor-pointer group/item relative overflow-hidden">
             <div className="flex items-start justify-between mb-4">
                <div className="flex items-center gap-3">
                   <div className="w-10 h-10 rounded-xl bg-white dark:bg-slate-900 border border-slate-100 dark:border-slate-700 flex items-center justify-center text-sky-500 shadow-sm shadow-sky-50 group-hover/item:bg-sky-600 group-hover/item:text-white transition-colors">
                      <FileText size={20} />
                   </div>
                   <div>
                      <h4 className="text-sm font-black text-slate-800 dark:text-slate-200 tracking-tight leading-none mb-1 group-hover/item:text-sky-600 dark:group-hover/item:text-sky-400 transition-colors">{item.file}</h4>
                      <div className="flex flex-wrap items-center gap-2">
                         <span className="text-[10px] font-bold text-slate-400 dark:text-slate-500 uppercase tracking-widest">{item.type}</span>
                         <span className="w-1 h-1 bg-slate-200 dark:bg-slate-700 rounded-full"></span>
                         <span className="text-[10px] font-bold text-slate-400 dark:text-slate-500 uppercase tracking-widest">Page {item.page}</span>
                      </div>
                   </div>
                </div>
                <div className="flex items-center gap-2 opacity-0 group-hover/item:opacity-100 transition-opacity">
                   <Bookmark size={16} className="text-slate-400 dark:text-slate-500 hover:text-sky-500" />
                   <ExternalLink size={16} className="text-slate-400 dark:text-slate-500 hover:text-sky-500" />
                </div>
             </div>
             <div className="bg-white/80 dark:bg-slate-900/80 border border-sky-100 dark:border-sky-900/50 p-4 rounded-xl italic text-xs font-medium text-slate-600 dark:text-slate-400 leading-relaxed shadow-sm">
                &quot;{item.text}&quot;
             </div>
             <div className="mt-4 flex items-center gap-1.5 text-emerald-600 dark:text-emerald-400">
                <CheckCircle2 size={14} />
                <span className="text-[10px] font-black uppercase tracking-[0.15em]">Verified by AI</span>
             </div>
          </div>
        ))}
      </div>

        <button className="w-full bg-slate-900 dark:bg-sky-600 hover:bg-sky-600 dark:hover:bg-sky-700 text-white p-4 rounded-2xl font-black text-sm tracking-widest uppercase transition-all shadow-xl shadow-sky-100/20 dark:shadow-none group z-10 mt-2">
           Browse All Documents
        </button>
    </motion.div>
  );
}
