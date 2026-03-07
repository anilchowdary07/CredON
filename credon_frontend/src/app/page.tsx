'use client';

import React, { useState, useEffect } from 'react';
import { Sidebar } from '@/components/dashboard/Sidebar';
import { Navbar } from '@/components/dashboard/Navbar';
import { CompanyCard } from '@/components/dashboard/CompanyCard';
import { RiskRadar } from '@/components/dashboard/RiskRadar';
import { CircularTradeGraph } from '@/components/dashboard/CircularTradeGraph';
import { AgentReports } from '@/components/dashboard/AgentReports';
import { EvidenceViewer } from '@/components/dashboard/EvidenceViewer';
import { DecisionPanel } from '@/components/dashboard/DecisionPanel';
import { CamReportModal } from '@/components/dashboard/CamReportModal';
import { CompanyAnalysisView } from '@/components/dashboard/CompanyAnalysisView';
import { AgentReportsView } from '@/components/dashboard/AgentReportsView';
import { RiskGraphView } from '@/components/dashboard/RiskGraphView';
import { EvidenceExplorerView } from '@/components/dashboard/EvidenceExplorerView';
import { CamReportView } from '@/components/dashboard/CamReportView';
import { UploadModal } from '@/components/dashboard/UploadModal';
import { useAnalysis } from '@/hooks/useAnalysis';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  ArrowRight, 
  FileCheck, 
  Zap,
  LayoutDashboard
} from 'lucide-react';

const mockCompanyData = {
  name: 'Intelli-Corp Solutions',
  industry: 'Technology & Cloud',
  riskRating: 'A+',
  loanDecision: 'Approve',
  riskScore: 18,
  healthScore: 92,
  location: 'Palo Alto, CA',
  founded: '2012'
};

export default function Dashboard() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [isCamModalOpen, setIsCamModalOpen] = useState(false);
  const [isUploadOpen, setIsUploadOpen] = useState(false);
  const analysis = useAnalysis();

  // Close upload modal and switch to dashboard when analysis completes
  useEffect(() => {
    if (analysis.status === 'done') {
      setIsUploadOpen(false);
    }
  }, [analysis.status]);

  // Map real API results to the CompanyCard data shape
  const companyCardData = analysis.data
    ? {
        name: analysis.data.companyName,
        industry: analysis.data.result?.sector ?? 'N/A',
        riskRating: analysis.data.decision?.credit_grade ?? mockCompanyData.riskRating,
        loanDecision: analysis.data.decision?.decision ?? mockCompanyData.loanDecision,
        riskScore: analysis.data.subScores
          ? Math.round(analysis.data.subScores.fraud_risk)
          : mockCompanyData.riskScore,
        healthScore: analysis.data.subScores
          ? Math.round(analysis.data.subScores.financial_health)
          : mockCompanyData.healthScore,
        location: 'India',
        founded: 'N/A',
      }
    : mockCompanyData;

  const getPageTitle = () => {
    switch(activeTab) {
      case 'dashboard': return { title: 'Strategic Overview', subtitle: 'Executive Fintech Dashboard', desc: 'Real-time credit appraisal for enterprise lending, powered by multi-agent intelligence.' };
      case 'company': return { title: 'Financial Intelligence', subtitle: 'Company Analysis', desc: 'Deep-dive into corporate health, market positioning, and growth trajectories.' };
      case 'reports': return { title: 'Agent Intelligence', subtitle: 'Autonomous Reports', desc: 'Synthesized insights from our specialized research, financial, and risk agents.' };
      case 'risk': return { title: 'Network Security', subtitle: 'Risk Graph', desc: 'Visualization of transaction relationships and circular trade detection.' };
      case 'evidence': return { title: 'Audit Trail', subtitle: 'Evidence Explorer', desc: 'Immutable links to source documentation and verified intelligence excerpts.' };
      case 'cam': return { title: 'Final Appraisal', subtitle: 'CAM Report', desc: 'Comprehensive Credit Appraisal Memo for committee review and approval.' };
      default: return { title: 'Overview', subtitle: 'Intelli-Credit', desc: 'AI-powered corporate credit appraisal system.' };
    }
  };

  const pageInfo = getPageTitle();

  return (
      <div className="flex min-h-screen bg-slate-50 dark:bg-[#0f172a] font-sans text-slate-900 dark:text-slate-100 selection:bg-sky-100 selection:text-sky-900 transition-colors duration-500">
        <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />
        
        <main className="flex-1 flex flex-col min-w-0 overflow-x-hidden">
          <Navbar />
          
          <div className="flex-1 p-8 md:p-12 space-y-12 max-w-[1600px] mx-auto w-full">
            {/* Header Section */}
            <div className="flex flex-col md:flex-row md:items-end justify-between gap-8 border-b border-slate-200 dark:border-slate-800 pb-12 relative overflow-hidden group">
              <div className="absolute top-0 right-0 w-[600px] h-[600px] bg-sky-50 dark:bg-sky-900/10 rounded-full translate-x-1/2 -translate-y-1/2 blur-[100px] -z-10 group-hover:bg-emerald-50/50 dark:group-hover:bg-emerald-900/10 transition-colors duration-1000"></div>
              
              <div className="space-y-4">
                 <div className="flex items-center gap-3 bg-white dark:bg-slate-900 w-fit px-5 py-2.5 rounded-2xl border border-slate-200 dark:border-slate-800 text-slate-500 dark:text-slate-400 font-black text-xs uppercase tracking-[0.2em] shadow-sm shadow-slate-100 dark:shadow-none group-hover:border-sky-200 dark:group-hover:border-sky-800 transition-colors">
                   <LayoutDashboard size={18} className="text-sky-600 dark:text-sky-400" />
                   <span>{pageInfo.title}</span>
                 </div>
                 <h1 className="text-6xl font-black text-slate-900 dark:text-white tracking-tighter leading-none group-hover:translate-x-1 transition-transform">
                   {pageInfo.subtitle.split(' ')[0]} <br/>
                   <span className="text-sky-600 dark:text-sky-400">{pageInfo.subtitle.split(' ').slice(1).join(' ')}</span>
                 </h1>
                 <p className="text-slate-500 dark:text-slate-400 font-medium text-xl leading-relaxed max-w-xl">{pageInfo.desc}</p>
              </div>

              <div className="flex flex-wrap items-center gap-4">
                 <button 
                   onClick={() => setIsCamModalOpen(true)}
                   className="group flex items-center gap-3 bg-slate-900 dark:bg-sky-600 hover:bg-sky-600 dark:hover:bg-sky-700 text-white px-8 py-5 rounded-[2rem] font-black text-sm uppercase tracking-widest transition-all shadow-2xl shadow-sky-200/50 dark:shadow-none hover:shadow-sky-400/50 hover:scale-[1.05]"
                 >
                   <FileCheck size={20} className="group-hover:rotate-12 transition-transform" />
                   <span>Generate CAM Report</span>
                   <ArrowRight size={20} className="group-hover:translate-x-1 transition-transform" />
                 </button>
                 <button
                   onClick={() => setIsUploadOpen(true)}
                   className="flex items-center gap-3 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 hover:border-emerald-600 dark:hover:border-emerald-500 text-slate-900 dark:text-slate-100 px-8 py-5 rounded-[2rem] font-black text-sm uppercase tracking-widest transition-all shadow-xl shadow-slate-200/50 dark:shadow-none hover:shadow-emerald-100 dark:hover:shadow-emerald-900/20"
                 >
                   <Zap size={20} className="text-emerald-500" />
                   <span>Run Deep Scan</span>
                 </button>
              </div>
            </div>

          <AnimatePresence mode="wait">
            <motion.div 
              key={activeTab}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.5, ease: "easeOut" }}
              className="space-y-12"
            >
                {activeTab === 'dashboard' && (
                  <>
                    {/* Section 1: Company Card */}
                    <CompanyCard data={companyCardData} />

                    {/* Section 2 & 3: Risk Radar & Trade Graph */}
                    <div className="grid grid-cols-1 xl:grid-cols-12 gap-10">
                      <div className="xl:col-span-4 h-full">
                         <RiskRadar subScores={analysis.data?.subScores} />
                      </div>
                      <div className="xl:col-span-8 h-full">
                         <CircularTradeGraph graphData={analysis.data?.evidence} />
                      </div>
                    </div>

                    {/* Section 4 & 5: Agent Reports & Evidence Viewer */}
                    <div className="grid grid-cols-1 xl:grid-cols-12 gap-10">
                      <div className="xl:col-span-8">
                         <AgentReports agentData={analysis.data?.agents} />
                      </div>
                      <div className="xl:col-span-4 h-full">
                         <EvidenceViewer evidenceData={analysis.data?.evidence} />
                      </div>
                    </div>

                    {/* Section 6: Final Decision */}
                    <DecisionPanel decisionData={analysis.data?.decision} />
                  </>
                )}
                {activeTab === 'company' && <CompanyAnalysisView />}
                {activeTab === 'reports' && <AgentReportsView />}
                {activeTab === 'risk' && <RiskGraphView />}
                {activeTab === 'evidence' && <EvidenceExplorerView />}
                {activeTab === 'cam' && (
                  <CamReportView
                    companyData={companyCardData}
                    camData={analysis.data?.cam}
                    jobId={analysis.data?.jobId}
                  />
                )}

            </motion.div>
          </AnimatePresence>
        </div>

        <footer className="p-8 border-t border-slate-200 dark:border-slate-800 text-center bg-white/50 dark:bg-slate-900/50 backdrop-blur-md">
           <div className="flex flex-col md:flex-row items-center justify-between gap-4 max-w-[1600px] mx-auto opacity-40 hover:opacity-100 transition-opacity">
              <span className="text-sm font-bold text-slate-500 dark:text-slate-400 uppercase tracking-widest">© 2026 Intelli-Credit AI Systems</span>
                <div className="flex items-center gap-6">
                   <a href="#" className="text-xs font-black uppercase tracking-widest hover:text-sky-600 dark:hover:text-sky-400 transition-colors text-slate-900 dark:text-slate-100">Documentation</a>
                   <a href="#" className="text-xs font-black uppercase tracking-widest hover:text-sky-600 dark:hover:text-sky-400 transition-colors text-slate-900 dark:text-slate-100">Privacy Policy</a>
                   <a href="#" className="text-xs font-black uppercase tracking-widest hover:text-sky-600 dark:hover:text-sky-400 transition-colors text-slate-900 dark:text-slate-100">API Status</a>
                </div>
           </div>
        </footer>
      </main>

      <CamReportModal 
        isOpen={isCamModalOpen} 
        onClose={() => setIsCamModalOpen(false)} 
        companyData={companyCardData} 
      />

      <UploadModal
        isOpen={isUploadOpen}
        onClose={() => setIsUploadOpen(false)}
        status={analysis.status}
        progress={analysis.progress}
        error={analysis.error}
        onRunDemo={analysis.runDemo}
        onUploadAndAnalyze={analysis.uploadAndAnalyze}
      />
    </div>
  );
}
