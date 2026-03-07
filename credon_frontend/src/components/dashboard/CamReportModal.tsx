'use client';

import React from 'react';
import { 
  X, 
  FileText, 
  Download, 
  Printer, 
  Building2, 
  UserCircle2, 
  TrendingUp, 
  Briefcase, 
  ShieldCheck,
  ChevronRight,
  ClipboardList,
  AlertCircle
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

interface CamReportModalProps {
  isOpen: boolean;
  onClose: () => void;
  companyData: any;
}

const sections = [
  { id: 'overview', title: 'Company Overview', icon: Building2, text: 'A leading technology solutions provider specializing in cloud infrastructure and enterprise software. Established in 2012 with a strong market presence in Asia and Europe.' },
  { id: 'character', title: 'Character', icon: UserCircle2, text: 'Management demonstrates high integrity with a clean track record. No legal disputes or credit defaults recorded in the history of the founders or the entity.' },
  { id: 'capacity', title: 'Capacity', icon: TrendingUp, text: 'Robust cash flow generation with a debt service coverage ratio (DSCR) of 2.8x. Operational efficiency has improved by 15% year-over-year.' },
  { id: 'capital', title: 'Capital', icon: Briefcase, text: 'Strong equity base with low leverage. Current net worth stands at $45M with a healthy reserve for future expansions.' },
  { id: 'collateral', title: 'Collateral', icon: ShieldCheck, text: 'Prime commercial real estate and intellectual property valued at 140% of the proposed loan amount.' },
  { id: 'conditions', title: 'Conditions', icon: ClipboardList, text: 'Favorable industry trends with increasing adoption of digital services. Loan to be used for R&D and market expansion.' },
  { id: 'risk', title: 'Risk Assessment', icon: AlertCircle, text: 'Primary risk is regional competition. Mitigated by long-term contracts and proprietary technology.' },
];

export function CamReportModal({ isOpen, onClose, companyData }: CamReportModalProps) {
  if (!isOpen) return null;

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-50 flex items-center justify-center p-4 md:p-10">
        <motion.div 
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          onClick={onClose}
          className="absolute inset-0 bg-slate-900/60 dark:bg-black/80 backdrop-blur-xl"
        />
        
        <motion.div 
          initial={{ opacity: 0, scale: 0.95, y: 40 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.95, y: 40 }}
          className="relative bg-white dark:bg-slate-900 w-full max-w-6xl h-full max-h-[90vh] rounded-[3rem] shadow-2xl overflow-hidden flex flex-col border border-white dark:border-slate-800"
        >
          <div className="p-8 border-b border-slate-100 dark:border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-6 sticky top-0 bg-white/95 dark:bg-slate-900/95 backdrop-blur-md z-10">
             <div className="flex items-center gap-4">
                <div className="w-14 h-14 bg-sky-600 rounded-2xl flex items-center justify-center text-white shadow-xl shadow-sky-200 dark:shadow-none">
                   <FileText size={32} />
                </div>
                <div>
                   <h2 className="text-3xl font-black text-slate-900 dark:text-white tracking-tight leading-none mb-1">CAM Report Preview</h2>
                   <div className="flex flex-wrap items-center gap-2">
                      <span className="text-[10px] font-black text-slate-400 dark:text-slate-500 uppercase tracking-widest">Credit Appraisal Memo</span>
                      <span className="w-1 h-1 bg-slate-200 dark:bg-slate-700 rounded-full"></span>
                      <span className="text-[10px] font-black text-sky-500 dark:text-sky-400 uppercase tracking-widest">Version 2.4 (Generated today)</span>
                   </div>
                </div>
             </div>
             
             <div className="flex items-center gap-4">
                <button className="flex items-center gap-2 bg-slate-50 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-300 px-6 py-3 rounded-2xl font-black text-xs uppercase tracking-widest hover:bg-slate-100 dark:hover:bg-slate-700 transition-colors">
                   <Printer size={18} />
                   <span className="hidden sm:inline">Print</span>
                </button>
                <button className="flex items-center gap-2 bg-sky-600 text-white px-8 py-4 rounded-2xl font-black text-xs uppercase tracking-widest hover:bg-sky-700 transition-all shadow-xl shadow-sky-200 dark:shadow-none hover:scale-[1.05]">
                   <Download size={18} />
                   <span className="hidden sm:inline">Download PDF</span>
                   <span className="sm:hidden">PDF</span>
                </button>
                <button 
                  onClick={onClose}
                  className="p-3 bg-slate-100 dark:bg-slate-800 rounded-2xl text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 hover:bg-slate-200 dark:hover:bg-slate-700 transition-all"
                >
                   <X size={24} />
                </button>
             </div>
          </div>

          <div className="flex-1 overflow-y-auto p-12 bg-slate-50/30 dark:bg-slate-950/30">
             <div className="max-w-4xl mx-auto space-y-16">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-12 border-b border-slate-200 dark:border-slate-800 pb-16">
                   <div className="space-y-6">
                      <div className="text-[10px] font-black text-slate-400 dark:text-slate-500 uppercase tracking-[0.3em]">Executive Summary</div>
                      <h3 className="text-4xl font-black text-slate-900 dark:text-white tracking-tight leading-tight">Corporate Credit Analysis for {companyData.name}</h3>
                      <p className="text-slate-500 dark:text-slate-400 font-medium text-lg leading-relaxed">The appraisal memo synthesizes all internal agent data, market reports, and risk indicators to provide a definitive recommendation for the Credit Committee.</p>
                   </div>
                     <div className="bg-white dark:bg-slate-900 p-8 rounded-3xl border border-slate-100 dark:border-slate-800 shadow-xl shadow-slate-200/50 dark:shadow-none space-y-8">
                        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                           <span className="text-xs font-black text-slate-400 dark:text-slate-500 uppercase tracking-widest">Final Recommendation</span>
                           <span className="bg-emerald-100 dark:bg-emerald-900/30 text-emerald-700 dark:text-emerald-400 text-[10px] font-black uppercase px-3 py-1.5 rounded-full tracking-widest border border-emerald-200 dark:border-emerald-800/50 w-fit">STRONG BUY / APPROVE</span>
                        </div>
                        <div className="flex items-center gap-6">
                           <div className="w-16 h-16 bg-sky-50 dark:bg-sky-900/30 rounded-2xl flex items-center justify-center text-sky-600 dark:text-sky-400 border border-sky-100 dark:border-sky-800">
                              <span className="text-2xl font-black tracking-tighter">A+</span>
                           </div>
                           <div>
                              <div className="text-sm font-black text-slate-800 dark:text-slate-200 tracking-tight">Investment Grade Rating</div>
                              <div className="text-xs font-medium text-slate-400 dark:text-slate-500">Probability of default: &lt; 0.05%</div>
                           </div>
                        </div>
                     </div>
                  </div>
  
                  <div className="space-y-10">
                     {sections.map((section) => (
                        <div key={section.id} className="group/sec">
                           <div className="flex items-center gap-4 mb-6">
                              <div className="w-10 h-10 bg-white dark:bg-slate-900 rounded-xl flex items-center justify-center text-slate-400 dark:text-slate-500 border border-slate-100 dark:border-slate-800 shadow-sm group-hover/sec:bg-sky-600 group-hover/sec:text-white transition-all group-hover/sec:border-sky-600 dark:group-hover/sec:border-sky-500 group-hover/sec:scale-110">
                                 <section.icon size={20} />
                              </div>
                              <h4 className="text-xl font-black text-slate-800 dark:text-slate-200 tracking-tight leading-none group-hover/sec:translate-x-1 transition-transform">{section.title}</h4>
                              <div className="flex-1 h-px bg-slate-100 dark:bg-slate-800 group-hover/sec:bg-sky-100 dark:group-hover/sec:bg-sky-900/50 transition-colors"></div>
                           </div>
                           <div className="pl-0 sm:pl-14">
                              <p className="text-slate-600 dark:text-slate-400 font-medium text-lg leading-relaxed bg-white dark:bg-slate-900 p-6 rounded-2xl border border-slate-50 dark:border-slate-800 shadow-sm shadow-slate-100 dark:shadow-none group-hover/sec:border-sky-100 dark:group-hover/sec:border-sky-800 group-hover/sec:shadow-md transition-all">
                                 {section.text}
                              </p>
                           </div>
                        </div>
                     ))}
                  </div>

                <div className="bg-slate-900 dark:bg-slate-800 rounded-[3rem] p-8 sm:p-16 text-white text-center space-y-8 relative overflow-hidden group/final border border-slate-800 dark:border-slate-700">
                   <div className="absolute top-0 right-0 p-8 transform group-hover/final:translate-x-2 group-hover/final:-translate-y-2 transition-transform opacity-10">
                      <ShieldCheck size={120} className="text-white" />
                   </div>
                   <h4 className="text-4xl font-black tracking-tighter mb-4 leading-none relative z-10">Final Appraisal Decision</h4>
                   <p className="text-white/60 dark:text-slate-400 font-medium text-xl max-w-2xl mx-auto leading-relaxed relative z-10">The committee is advised to approve a credit limit of $2.5M with an 8.75% APR, subject to quarterly financial reviews.</p>
                   <div className="flex flex-col sm:flex-row items-center justify-center gap-10 pt-8 relative z-10">
                      <div className="flex flex-col items-center">
                         <div className="w-16 h-16 rounded-full border-2 border-white/20 flex items-center justify-center mb-4 overflow-hidden shadow-2xl">
                            <img src="https://api.dicebear.com/7.x/avataaars/svg?seed=Felix" alt="Signatory" />
                         </div>
                         <span className="text-sm font-black tracking-widest uppercase">Alex Rivera</span>
                         <span className="text-[10px] font-bold text-white/40 uppercase tracking-[0.2em] mt-1">Lead Analyst</span>
                      </div>
                        <div className="flex flex-col items-center">
                           <div className="w-16 h-16 rounded-full border-2 border-white/20 flex items-center justify-center mb-4 overflow-hidden shadow-2xl bg-sky-500">
                              <span className="text-xl font-black">JS</span>
                           </div>
                           <span className="text-sm font-black tracking-widest uppercase">Jane Smith</span>
                           <span className="text-[10px] font-bold text-white/40 uppercase tracking-[0.2em] mt-1">Head of Risk</span>
                        </div>
                   </div>
                </div>
             </div>
          </div>
        </motion.div>
      </div>
    </AnimatePresence>
  );
}
