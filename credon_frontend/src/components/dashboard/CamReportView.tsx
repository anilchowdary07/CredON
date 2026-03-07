'use client';

import React, { useState } from 'react';
import { 
  FileCheck, 
  Download, 
  Printer, 
  CheckCircle2, 
  Building2, 
  ShieldCheck, 
  Users, 
  Briefcase, 
  TrendingUp, 
  Scale, 
  FileText,
  AlertCircle
} from 'lucide-react';
import { cn } from '@/lib/utils';
import { CamReport } from '@/lib/api';
import { api } from '@/lib/api';

const NAV_SECTIONS = [
  { id: 'overview', title: 'Company Overview', icon: Building2 },
  { id: 'character', title: 'Character', icon: Users },
  { id: 'capacity', title: 'Capacity', icon: TrendingUp },
  { id: 'capital', title: 'Capital', icon: Briefcase },
  { id: 'collateral', title: 'Collateral', icon: ShieldCheck },
  { id: 'conditions', title: 'Conditions', icon: Scale },
  { id: 'risk', title: 'Risk Assessment', icon: AlertCircle },
  { id: 'recommendation', title: 'Final Recommendation', icon: FileCheck },
];

interface CamReportViewProps {
  companyData: any;
  camData?: CamReport;
  jobId?: string;
}

export function CamReportView({ companyData, camData, jobId }: CamReportViewProps) {
  const [activeSection, setActiveSection] = useState('overview');

  // Build nav sections — if real CAM, map backend sections to nav
  const sections = camData
    ? camData.sections.map((s, idx) => ({
        id: `section-${idx}`,
        title: s.heading,
        icon: NAV_SECTIONS[idx % NAV_SECTIONS.length].icon,
      }))
    : NAV_SECTIONS;

  const activeCamSection = camData
    ? camData.sections.find((_, idx) => `section-${idx}` === activeSection) ?? camData.sections[0]
    : null;

  const reportTitle = camData?.title ?? 'Credit Appraisal Memo';
  const reportRef = camData?.reference ?? 'CAM-IC-99283';
  const reportDate = camData?.date ?? 'March 4, 2026';

  return (
    <div className="space-y-12 animate-in fade-in slide-in-from-bottom-4 duration-700 pb-20">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 border-b border-slate-200 pb-12">
          <div>
             <h2 className="text-4xl font-black text-slate-900 flex items-center gap-4 tracking-tight leading-none uppercase italic tracking-wider">
                <FileCheck className="text-sky-600" size={40} />
                {reportTitle}
             </h2>
             <p className="text-slate-500 font-medium text-lg max-w-2xl leading-relaxed">Generated on {reportDate} • ID: {reportRef}</p>
          </div>
          <div className="flex gap-3">
             <button className="flex items-center gap-3 bg-white border border-slate-200 text-slate-900 px-6 py-4 rounded-2xl font-black text-xs uppercase tracking-widest hover:border-sky-600 transition-all shadow-xl shadow-slate-100" onClick={() => window.print()}>
                <Printer size={18} />
                Print
             </button>
             {jobId ? (
               <a
                 href={api.getCamPdfUrl(jobId)}
                 target="_blank"
                 rel="noopener noreferrer"
                 className="flex items-center gap-3 bg-slate-900 text-white px-8 py-4 rounded-2xl font-black text-xs uppercase tracking-widest hover:bg-sky-600 transition-all shadow-2xl shadow-sky-200/50"
               >
                 <Download size={18} />
                 Download PDF
               </a>
             ) : (
               <button className="flex items-center gap-3 bg-slate-900 text-white px-8 py-4 rounded-2xl font-black text-xs uppercase tracking-widest hover:bg-sky-600 transition-all shadow-2xl shadow-sky-200/50">
                 <Download size={18} />
                 Download PDF
               </button>
             )}
          </div>
        </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-10">
        <div className="lg:col-span-3 space-y-3">
           <div className="bg-white rounded-[2.5rem] border border-slate-200 p-6 shadow-sm">
              <h3 className="text-[10px] font-black uppercase tracking-[0.2em] text-slate-400 mb-6 flex items-center gap-2">
                 <FileText size={14} />
                 Report Sections
              </h3>
              <nav className="space-y-2">
                   {sections.map((section) => (
                     <button
                       key={section.id}
                       onClick={() => setActiveSection(section.id)}
                       className={cn(
                         "w-full flex items-center gap-3 p-4 rounded-xl transition-all text-left group",
                         activeSection === section.id 
                           ? "bg-sky-600 text-white shadow-xl shadow-sky-100" 
                           : "text-slate-600 hover:bg-slate-50 hover:text-sky-600"
                       )}
                     >
                        <section.icon size={20} className={cn(
                          "shrink-0 transition-transform",
                          activeSection === section.id ? "scale-110" : "group-hover:scale-110"
                        )} />
                        <span className="font-bold text-xs uppercase tracking-widest truncate">{section.title}</span>
                        {activeSection === section.id && (
                          <CheckCircle2 size={16} className="ml-auto text-sky-300" />
                        )}
                     </button>
                   ))}
              </nav>
           </div>

           <div className="bg-emerald-600 rounded-[2.5rem] p-8 text-white shadow-xl relative overflow-hidden group">
              <div className="absolute top-0 right-0 w-32 h-32 bg-white/10 rounded-full translate-x-12 -translate-y-12 blur-[40px] opacity-50 group-hover:opacity-100 transition-opacity"></div>
              <h4 className="text-[10px] font-black uppercase tracking-[0.2em] text-emerald-100 mb-4 flex items-center gap-2">
                 <CheckCircle2 size={14} />
                 Final Status
              </h4>
              <p className="text-3xl font-black mb-1 uppercase italic tracking-tighter leading-none">Approved</p>
              <p className="text-sm font-bold text-emerald-100 mb-6 uppercase tracking-widest leading-relaxed">Credit Rating: A+</p>
              <button className="w-full bg-white text-emerald-600 py-3 rounded-xl font-black text-xs uppercase tracking-widest hover:bg-emerald-50 transition-colors">Confirm Decision</button>
           </div>
        </div>

        <div className="lg:col-span-9">
             <div className="bg-white rounded-[3rem] border border-slate-200 p-12 shadow-2xl shadow-slate-100 min-h-[800px] relative overflow-hidden">
                <div className="absolute top-0 right-0 p-12 opacity-10 pointer-events-none">
                   <Building2 size={300} className="text-sky-900" />
                </div>

                {/* Real CAM section content from backend */}
                {camData && activeCamSection && (
                  <div className="space-y-8 animate-in fade-in slide-in-from-right-4 duration-500">
                    <div className="space-y-4">
                      <h3 className="text-3xl font-black text-slate-900 tracking-tight leading-none uppercase italic tracking-wider">
                        {activeCamSection.heading}
                      </h3>
                      <div className="h-1.5 w-24 bg-sky-600 rounded-full"></div>
                    </div>
                    <div className="prose prose-slate max-w-none">
                      <p className="text-slate-600 text-lg leading-relaxed font-medium bg-slate-50 p-8 rounded-3xl border border-slate-100 shadow-inner whitespace-pre-wrap">
                        {activeCamSection.content}
                      </p>
                    </div>
                  </div>
                )}

                {/* Static mock overview for when no real CAM data exists */}
                {!camData && activeSection === 'overview' && (
                  <div className="space-y-10 animate-in fade-in slide-in-from-right-4 duration-500">
                     <div className="space-y-4">
                        <h3 className="text-3xl font-black text-slate-900 tracking-tight leading-none uppercase italic tracking-wider">Company Profile</h3>
                        <div className="h-1.5 w-24 bg-sky-600 rounded-full"></div>
                     </div>

                   <div className="grid grid-cols-1 md:grid-cols-2 gap-10">
                      <div className="space-y-8">
                         <div>
                            <p className="text-[10px] font-black uppercase tracking-[0.2em] text-slate-400 mb-2">Legal Entity Name</p>
                            <p className="text-xl font-bold text-slate-800 tracking-tight">{companyData.name}</p>
                         </div>
                         <div>
                            <p className="text-[10px] font-black uppercase tracking-[0.2em] text-slate-400 mb-2">Headquarters</p>
                            <p className="text-xl font-bold text-slate-800 tracking-tight">{companyData.location}</p>
                         </div>
                         <div>
                            <p className="text-[10px] font-black uppercase tracking-[0.2em] text-slate-400 mb-2">Industry Sector</p>
                            <p className="text-xl font-bold text-slate-800 tracking-tight">{companyData.industry}</p>
                         </div>
                      </div>
                      <div className="space-y-8">
                         <div>
                            <p className="text-[10px] font-black uppercase tracking-[0.2em] text-slate-400 mb-2">Year Founded</p>
                            <p className="text-xl font-bold text-slate-800 tracking-tight">{companyData.founded}</p>
                         </div>
                         <div>
                            <p className="text-[10px] font-black uppercase tracking-[0.2em] text-slate-400 mb-2">Registration ID</p>
                            <p className="text-xl font-bold text-slate-800 tracking-tight">US-DEL-99283-X</p>
                         </div>
                         <div>
                            <p className="text-[10px] font-black uppercase tracking-[0.2em] text-slate-400 mb-2">Primary Auditor</p>
                            <p className="text-xl font-bold text-slate-800 tracking-tight">PriceWaterhouseCoopers</p>
                         </div>
                      </div>
                   </div>

                   <div className="pt-10 border-t border-slate-100">
                      <p className="text-[10px] font-black uppercase tracking-[0.2em] text-slate-400 mb-4">Executive Summary</p>
                      <p className="text-slate-600 text-lg leading-relaxed font-medium bg-slate-50 p-8 rounded-3xl border border-slate-100 shadow-inner italic">
                         &quot;Run a deep scan to generate a live Credit Appraisal Memo based on real financial documents and AI agent analysis.&quot;
                      </p>
                   </div>
                </div>
              )}

                {!camData && activeSection !== 'overview' && (
                  <div className="h-full flex flex-col items-center justify-center text-center p-12 animate-in fade-in slide-in-from-right-4 duration-500">
                     <div className="w-24 h-24 bg-sky-50 rounded-[2rem] flex items-center justify-center text-sky-600 mb-8 animate-pulse shadow-xl shadow-sky-100">
                        <FileText size={48} />
                     </div>
                     <h2 className="text-4xl font-black text-slate-900 tracking-tight leading-none mb-4 uppercase italic tracking-wider">Run a Deep Scan First</h2>
                     <p className="text-slate-500 font-medium text-lg max-w-md">Click <span className="text-sky-600 font-bold">Run Deep Scan</span> on the dashboard to generate the full <span className="text-sky-600 font-bold">{sections.find(s => s.id === activeSection)?.title}</span> section.</p>
                  </div>
                )}
           </div>
        </div>
      </div>
    </div>
  );
}
