'use client';

import React from 'react';
import { motion } from 'framer-motion';
import { 
  TrendingUp, 
  Users, 
  Globe, 
  Briefcase,
  ArrowUpRight,
  Target,
  BarChart3
} from 'lucide-react';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';
import { useTheme } from 'next-themes';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

export function CompanyAnalysisView() {
  const { theme } = useTheme();
  const isDark = theme === 'dark';

  const financialData = {
    labels: ['2020', '2021', '2022', '2023', '2024 (Proj)'],
      datasets: [
        {
          label: 'Revenue (M$)',
          data: [42, 58, 75, 92, 115],
          borderColor: 'rgb(2, 132, 199)',
          backgroundColor: isDark ? 'rgba(2, 132, 199, 0.2)' : 'rgba(2, 132, 199, 0.1)',
          fill: true,
          tension: 0.4,
        },
      {
        label: 'EBITDA (M$)',
        data: [12, 18, 24, 31, 42],
        borderColor: 'rgb(16, 185, 129)',
        backgroundColor: isDark ? 'rgba(16, 185, 129, 0.2)' : 'rgba(16, 185, 129, 0.1)',
        fill: true,
        tension: 0.4,
      }
    ]
  };

  const metrics = [
    { label: 'Revenue Growth', value: '+24.5%', icon: TrendingUp, color: 'text-emerald-600 dark:text-emerald-400', bg: 'bg-emerald-50 dark:bg-emerald-900/30' },
    { label: 'Net Profit Margin', value: '18.2%', icon: Target, color: 'text-sky-600 dark:text-sky-400', bg: 'bg-sky-50 dark:bg-sky-900/30' },
    { label: 'Market Share', value: '12.4%', icon: Globe, color: 'text-amber-600 dark:text-amber-400', bg: 'bg-amber-50 dark:bg-amber-900/30' },
    { label: 'Employee Count', value: '450+', icon: Users, color: 'text-rose-600 dark:text-rose-400', bg: 'bg-rose-50 dark:bg-rose-900/30' },
  ];

  return (
    <div className="space-y-10 animate-in fade-in slide-in-from-bottom-4 duration-700">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        {metrics.map((metric, i) => (
          <motion.div
            key={metric.label}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
            className="bg-white dark:bg-slate-900 p-6 rounded-[2rem] border border-slate-200 dark:border-slate-800 shadow-sm hover:shadow-xl dark:hover:shadow-sky-900/10 transition-all group"
          >
            <div className={`w-12 h-12 ${metric.bg} rounded-2xl flex items-center justify-center mb-4 group-hover:scale-110 transition-transform`}>
              <metric.icon className={metric.color} size={24} />
            </div>
            <p className="text-slate-500 dark:text-slate-400 font-bold text-xs uppercase tracking-widest mb-1">{metric.label}</p>
            <h3 className="text-3xl font-black text-slate-900 dark:text-white">{metric.value}</h3>
          </motion.div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 bg-white dark:bg-slate-900 p-8 rounded-[3rem] border border-slate-200 dark:border-slate-800 shadow-xl shadow-slate-100 dark:shadow-none">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
            <h3 className="text-2xl font-black text-slate-900 dark:text-white tracking-tight flex items-center gap-3">
              <BarChart3 className="text-sky-600 dark:text-sky-400" />
              Financial Performance
            </h3>
            <div className="flex gap-2">
               <span className="px-3 py-1 bg-sky-50 dark:bg-sky-900/30 text-sky-600 dark:text-sky-400 rounded-full text-xs font-bold uppercase tracking-tighter">Revenue</span>
               <span className="px-3 py-1 bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400 rounded-full text-xs font-bold uppercase tracking-tighter">EBITDA</span>
            </div>
          </div>
          <div className="h-[400px]">
            <Line 
              data={financialData} 
              options={{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                  legend: { display: false },
                  tooltip: {
                    backgroundColor: isDark ? '#0f172a' : '#1e293b',
                    padding: 12,
                    titleFont: { size: 14, weight: 'bold' },
                    bodyFont: { size: 13 },
                    cornerRadius: 8,
                  }
                },
                scales: {
                  y: { 
                    grid: { color: isDark ? 'rgba(148, 163, 184, 0.1)' : '#f1f5f9' }, 
                    ticks: { color: isDark ? '#94a3b8' : '#64748b', font: { weight: '600' } } 
                  },
                  x: { 
                    grid: { display: false }, 
                    ticks: { color: isDark ? '#94a3b8' : '#64748b', font: { weight: '600' } } 
                  }
                }
              }}
            />
          </div>
        </div>

        <div className="bg-slate-900 dark:bg-slate-800 p-8 rounded-[3rem] text-white shadow-2xl shadow-sky-950/20 flex flex-col justify-between relative overflow-hidden group border border-slate-800 dark:border-slate-700">
          <div className="absolute top-0 right-0 w-64 h-64 bg-sky-600 rounded-full translate-x-1/2 -translate-y-1/2 blur-[80px] opacity-20 group-hover:opacity-40 transition-opacity"></div>
          
          <div>
            <h3 className="text-2xl font-black mb-6 tracking-tight">Market Positioning</h3>
            <p className="text-slate-400 font-medium mb-8 leading-relaxed">Intelli-Corp maintains a strong competitive advantage in the AI sector with high R&D investment and a growing patent portfolio.</p>
            
            <div className="space-y-6">
              {[
                { label: 'Innovation Index', value: 94, color: 'bg-sky-400' },
                { label: 'Operational Efficiency', value: 88, color: 'bg-emerald-400' },
                { label: 'Customer Retention', value: 91, color: 'bg-rose-400' },
              ].map((item) => (
                <div key={item.label}>
                  <div className="flex justify-between text-sm font-bold uppercase tracking-widest mb-2">
                    <span>{item.label}</span>
                    <span>{item.value}%</span>
                  </div>
                  <div className="h-2 w-full bg-slate-800 dark:bg-slate-900 rounded-full overflow-hidden shadow-inner">
                    <motion.div 
                      initial={{ width: 0 }}
                      whileInView={{ width: `${item.value}%` }}
                      transition={{ duration: 1, ease: "easeOut" }}
                      className={`h-full ${item.color} shadow-lg shadow-sky-500/20`}
                    ></motion.div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <button className="mt-12 w-full bg-white text-slate-900 py-4 rounded-2xl font-black text-xs uppercase tracking-widest hover:bg-sky-50 transition-colors flex items-center justify-center gap-2 group/btn">
            View Peer Analysis
            <ArrowUpRight size={16} className="group-hover/btn:translate-x-0.5 group-hover/btn:-translate-y-0.5 transition-transform" />
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="bg-white dark:bg-slate-900 p-8 rounded-[3rem] border border-slate-200 dark:border-slate-800 shadow-xl dark:shadow-none">
           <h3 className="text-xl font-black text-slate-900 dark:text-white mb-6 flex items-center gap-3">
              <Briefcase className="text-amber-500" />
              Corporate Structure
           </h3>
           <div className="space-y-4">
                {[
                  { name: 'Intelli-Corp Solutions', role: 'Headquarters', share: 'Main' },
                  { name: 'AI Research Labs LLC', role: 'Subsidiary', share: '85%' },
                  { name: 'Cloud Infrastructure Ltd', role: 'Subsidiary', share: '100%' },
                ].map((entity) => (
                  <div key={entity.name} className="flex items-center justify-between p-4 rounded-2xl bg-slate-50 dark:bg-slate-800/50 border border-slate-100 dark:border-slate-800 hover:border-sky-200 dark:hover:border-sky-800 transition-colors">
                     <div>
                        <h4 className="font-bold text-slate-900 dark:text-slate-200">{entity.name}</h4>
                        <p className="text-xs text-slate-500 dark:text-slate-500 font-bold uppercase tracking-tighter">{entity.role}</p>
                     </div>
                     <div className="text-right">
                        <span className="font-black text-sky-600 dark:text-sky-400">{entity.share}</span>
                     </div>
                  </div>
                ))}
             </div>
          </div>
  
          <div className="bg-gradient-to-br from-sky-600 to-sky-800 dark:from-sky-700 dark:to-sky-900 p-8 rounded-[3rem] text-white shadow-xl">
             <h3 className="text-xl font-black mb-6 flex items-center gap-3 text-sky-100">
                <TrendingUp className="text-emerald-400" />
                Growth Strategy
             </h3>
             <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div className="bg-white/10 dark:bg-black/20 backdrop-blur-md p-6 rounded-2xl border border-white/20">
                   <h4 className="font-bold text-emerald-400 mb-2">Expansion</h4>
                   <p className="text-sm text-sky-100 leading-relaxed">Aggressive entry into the European market planned for Q3 2026.</p>
                </div>
                <div className="bg-white/10 dark:bg-black/20 backdrop-blur-md p-6 rounded-2xl border border-white/20">
                   <h4 className="font-bold text-amber-400 mb-2">R&D</h4>
                   <p className="text-sm text-sky-100 leading-relaxed">Developing proprietary LLM for specialized legal analysis.</p>
                </div>
             </div>
             <p className="mt-8 text-sky-200 text-sm italic font-medium">&quot;Positioned to disrupt traditional credit appraisal through autonomous agent workflows.&quot;</p>
          </div>
      </div>
    </div>
  );
}
