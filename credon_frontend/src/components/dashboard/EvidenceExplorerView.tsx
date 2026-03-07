'use client';

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Search, 
  FileText, 
  ChevronRight, 
  ExternalLink, 
  Eye, 
  Download, 
  Highlighter, 
  Filter, 
  CheckCircle2,
  FileCheck
} from 'lucide-react';
import { cn } from '@/lib/utils';

const documents = [
  { id: 1, name: 'Certificate of Incorporation', type: 'Legal', date: '2012-05-14', size: '2.4 MB', status: 'verified' },
  { id: 2, name: 'Audited Financial Statement 2024', type: 'Financial', date: '2024-03-22', size: '15.8 MB', status: 'verified' },
  { id: 3, name: 'Board Resolution for Loan', type: 'Compliance', date: '2025-11-05', size: '1.1 MB', status: 'pending' },
  { id: 4, name: 'GST Filing Report Q4 2024', type: 'Tax', date: '2025-01-15', size: '4.2 MB', status: 'verified' },
  { id: 5, name: 'Director KYC Documents', type: 'Compliance', date: '2025-10-20', size: '8.5 MB', status: 'verified' },
  { id: 6, name: 'Bank Account Statements (6m)', type: 'Financial', date: '2026-02-28', size: '24.1 MB', status: 'verified' },
];

const evidenceExcerpts = [
  { 
    id: 1, 
    docId: 2, 
    text: "The company's net asset value has increased by 15% year-over-year, reaching $85.4M as of December 31, 2024.", 
    page: 12, 
    tags: ['Solvency', 'Assets'],
    confidence: 98
  },
  { 
    id: 2, 
    docId: 2, 
    text: "Current liabilities include short-term debt of $4.2M, which is fully covered by current cash equivalents.", 
    page: 24, 
    tags: ['Liquidity', 'Debt'],
    confidence: 95
  },
  { 
    id: 3, 
    docId: 6, 
    text: "Regular monthly inflows of $2.1M on average, primarily from blue-chip technology clients.", 
    page: 2, 
    tags: ['Cash Flow', 'Income'],
    confidence: 100
  },
  { 
    id: 4, 
    docId: 4, 
    text: "No discrepancies found in tax filings. All returns submitted and processed correctly.", 
    page: 1, 
    tags: ['Compliance', 'Tax'],
    confidence: 99
  }
];

export function EvidenceExplorerView() {
  const [selectedDocId, setSelectedDocId] = useState<number | null>(null);
  const [searchTerm, setSearchTerm] = useState('');

  const filteredExcerpts = evidenceExcerpts.filter(e => 
    e.text.toLowerCase().includes(searchTerm.toLowerCase()) ||
    e.tags.some(t => t.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  return (
    <div className="space-y-10 animate-in fade-in slide-in-from-bottom-4 duration-700">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 border-b border-slate-200 dark:border-slate-800 pb-10">
        <div className="space-y-3">
             <h2 className="text-3xl font-black text-slate-900 dark:text-white flex items-center gap-3 tracking-tight leading-none uppercase italic tracking-wider">
                <Search className="text-sky-600 dark:text-sky-400" />
                Evidence Explorer
             </h2>
             <p className="text-slate-500 dark:text-slate-400 font-medium text-lg max-w-2xl leading-relaxed">Immutable audit trail linking credit decisions directly to verified source documentation.</p>
          </div>
          <div className="flex gap-4">
             <div className="relative group min-w-0 flex-1 md:flex-initial">
                <Search size={18} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400 group-hover:text-sky-600 transition-colors" />
                <input 
                  type="text" 
                  placeholder="Search extracted evidence..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-12 pr-6 py-4 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl w-full md:w-80 font-bold text-xs uppercase tracking-widest focus:outline-none focus:ring-2 focus:ring-sky-500 transition-all shadow-xl shadow-slate-100 dark:shadow-none"
                />
             </div>
             <button className="p-4 bg-slate-900 dark:bg-slate-800 text-white rounded-2xl hover:bg-sky-600 transition-colors shadow-lg">
                <Filter size={20} />
             </button>
          </div>
        </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-10">
        <div className="xl:col-span-4 space-y-6">
           <h3 className="text-xs font-black uppercase tracking-[0.2em] text-slate-400 dark:text-slate-500 flex items-center gap-2">
              <FileCheck size={14} />
              Source Documents ({documents.length})
           </h3>
           <div className="space-y-4">
              {documents.map((doc) => (
                  <motion.div
                    key={doc.id}
                    whileHover={{ x: 4 }}
                    onClick={() => setSelectedDocId(doc.id)}
                    className={cn(
                      "p-5 rounded-[2rem] border transition-all cursor-pointer flex items-center gap-4 relative overflow-hidden group",
                      selectedDocId === doc.id 
                        ? "bg-sky-600 border-sky-600 text-white shadow-2xl shadow-sky-200 dark:shadow-none" 
                        : "bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 hover:border-sky-600 dark:hover:border-sky-500 shadow-sm"
                    )}
                  >
                     <div className={cn(
                       "w-12 h-12 rounded-2xl flex items-center justify-center transition-colors",
                       selectedDocId === doc.id ? "bg-white/20" : "bg-slate-100 dark:bg-slate-800 group-hover:bg-sky-50 dark:group-hover:bg-sky-900/30"
                     )}>
                        <FileText className={selectedDocId === doc.id ? "text-white" : "text-sky-600 dark:text-sky-400"} size={24} />
                     </div>
                     <div className="flex-1 min-w-0">
                        <h4 className="font-black text-sm tracking-tight truncate">{doc.name}</h4>
                        <p className={cn(
                          "text-[10px] font-black uppercase tracking-widest",
                          selectedDocId === doc.id ? "text-sky-100" : "text-slate-400 dark:text-slate-500"
                        )}>{doc.type} • {doc.date}</p>
                     </div>
                     {doc.status === 'verified' && (
                       <CheckCircle2 size={16} className={selectedDocId === doc.id ? "text-emerald-300" : "text-emerald-500"} />
                     )}
                  </motion.div>
              ))}
           </div>
        </div>

        <div className="xl:col-span-8 space-y-8">
           <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <h3 className="text-xs font-black uppercase tracking-[0.2em] text-slate-400 dark:text-slate-500 flex items-center gap-2">
                   <Highlighter size={14} />
                   Verified Intelligence Excerpts ({filteredExcerpts.length})
                </h3>
                <button className="flex items-center gap-2 text-xs font-black uppercase tracking-widest text-sky-600 dark:text-sky-400 hover:text-sky-800 dark:hover:text-sky-300 transition-colors">
                   Export All Evidence <Download size={14} />
                </button>
             </div>

             <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <AnimatePresence mode="popLayout">
                   {filteredExcerpts.map((excerpt, i) => {
                     const doc = documents.find(d => d.id === excerpt.docId);
                     return (
                       <motion.div
                         key={excerpt.id}
                         initial={{ opacity: 0, y: 20 }}
                         animate={{ opacity: 1, y: 0 }}
                         exit={{ opacity: 0, scale: 0.95 }}
                         transition={{ delay: i * 0.1 }}
                         className="bg-white dark:bg-slate-900 p-8 rounded-[3rem] border border-slate-200 dark:border-slate-800 shadow-xl shadow-slate-100 dark:shadow-none hover:shadow-2xl transition-all group relative overflow-hidden"
                       >
                          <div className="absolute top-0 right-0 p-6 flex gap-2 translate-y-2 opacity-0 group-hover:translate-y-0 group-hover:opacity-100 transition-all">
                             <button className="p-2 bg-slate-900 dark:bg-slate-800 text-white rounded-xl hover:bg-sky-600 transition-colors"><Eye size={16} /></button>
                             <button className="p-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 rounded-xl hover:bg-sky-600 transition-colors"><ExternalLink size={16} /></button>
                          </div>

                          <div className="flex items-center gap-2 mb-6">
                             <div className="px-3 py-1 bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400 rounded-full text-[10px] font-black uppercase tracking-widest">
                                {excerpt.confidence}% AI Match
                             </div>
                             <div className="px-3 py-1 bg-slate-100 dark:bg-slate-800 text-slate-500 dark:text-slate-400 rounded-full text-[10px] font-black uppercase tracking-widest">
                                Page {excerpt.page}
                             </div>
                          </div>

                          <p className="text-slate-700 dark:text-slate-300 font-bold text-lg leading-relaxed mb-8 italic border-l-4 border-sky-600 dark:border-sky-500 pl-4 py-1">
                             &quot;{excerpt.text}&quot;
                          </p>

                          <div className="flex flex-wrap gap-2 mb-8">
                             {excerpt.tags.map(tag => (
                               <span key={tag} className="px-3 py-1 bg-sky-50 dark:bg-sky-900/30 text-sky-600 dark:text-sky-400 rounded-lg text-[10px] font-black uppercase tracking-widest">#{tag}</span>
                             ))}
                          </div>

                          <div className="pt-6 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between">
                             <div className="flex items-center gap-3">
                                <div className="w-8 h-8 bg-slate-100 dark:bg-slate-800 rounded-lg flex items-center justify-center text-slate-400">
                                   <FileText size={18} />
                                </div>
                                <span className="text-[10px] font-black uppercase tracking-widest text-slate-400 dark:text-slate-500 max-w-[150px] truncate">{doc?.name}</span>
                             </div>
                             <button className="text-xs font-black uppercase tracking-widest text-sky-600 dark:text-sky-400 flex items-center gap-1 group/btn">
                                View Page <ChevronRight size={14} className="group-hover/btn:translate-x-1 transition-transform" />
                             </button>
                          </div>
                     </motion.div>
                   );
                 })}
                </AnimatePresence>
             </div>

             {filteredExcerpts.length === 0 && (
               <div className="bg-slate-50 dark:bg-slate-900/50 border-2 border-dashed border-slate-200 dark:border-slate-800 rounded-[3rem] p-20 text-center">
                  <div className="w-20 h-20 bg-slate-100 dark:bg-slate-800 rounded-full flex items-center justify-center mx-auto mb-6 text-slate-300 dark:text-slate-600">
                     <Search size={40} />
                  </div>
                  <h3 className="text-2xl font-black text-slate-900 dark:text-white mb-2 uppercase tracking-tight italic">No matches found</h3>
                  <p className="text-slate-500 dark:text-slate-400 font-medium">Try searching for keywords like &quot;Revenue&quot;, &quot;Liabilities&quot;, or &quot;Tax&quot;.</p>
               </div>
             )}
          </div>
      </div>
    </div>
  );
}

