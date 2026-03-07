'use client';

import React from 'react';
import { 
  Building2, 
  MapPin, 
  Clock, 
  TrendingUp, 
  ShieldCheck, 
  ShieldAlert,
  ArrowUpRight,
  Target
} from 'lucide-react';
import { cn } from '@/lib/utils';
import { motion } from 'framer-motion';

interface RiskMeterProps {
  score: number;
  label: string;
}

export function RiskMeter({ score, label }: RiskMeterProps) {
  const getProgressColor = (s: number) => {
    if (s >= 80) return "bg-emerald-500";
    if (s >= 60) return "bg-teal-500";
    if (s >= 40) return "bg-yellow-500";
    if (s >= 20) return "bg-orange-500";
    return "bg-red-500";
  };

  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center justify-between">
        <span className="text-xs font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{label}</span>
        <span className="text-sm font-black text-slate-800 dark:text-slate-200 tracking-tighter">{score}%</span>
      </div>
      <div className="h-2.5 w-full bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden shadow-inner">
        <motion.div 
          initial={{ width: 0 }}
          animate={{ width: `${score}%` }}
          transition={{ duration: 1, ease: "easeOut" }}
          className={cn("h-full rounded-full shadow-lg", getProgressColor(score))}
        />
      </div>
    </div>
  );
}

export function CompanyCard({ data }: { data: any }) {
  const { 
    name, 
    industry, 
    riskRating, 
    loanDecision, 
    riskScore, 
    healthScore,
    location,
    founded
  } = data;

  const isApproved = loanDecision === 'Approve';

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl p-8 flex flex-col md:flex-row gap-10 shadow-xl shadow-slate-100/50 dark:shadow-none hover:shadow-2xl hover:shadow-sky-100/40 dark:hover:shadow-sky-900/20 transition-all duration-500 relative overflow-hidden group"
    >
      <div className="absolute top-0 right-0 w-64 h-64 bg-sky-50 dark:bg-sky-900/20 rounded-full -translate-y-32 translate-x-32 blur-3xl group-hover:bg-sky-100/60 dark:group-hover:bg-sky-800/30 transition-colors"></div>
      
      <div className="flex-1 space-y-8 z-10">
        <div className="flex items-start gap-6">
          <div className="w-20 h-20 rounded-2xl bg-sky-600 flex items-center justify-center text-white shadow-2xl shadow-sky-200 dark:shadow-none ring-4 ring-sky-50 dark:ring-sky-900/30 shrink-0">
            <Building2 size={36} />
          </div>
          <div className="space-y-2 pt-1">
            <div className="flex items-center gap-3">
              <h1 className="text-3xl font-black text-slate-900 dark:text-white tracking-tight leading-none">{name}</h1>
              <span className="bg-sky-100 dark:bg-sky-900/50 text-sky-700 dark:text-sky-300 text-[10px] font-black uppercase px-2.5 py-1 rounded-full tracking-widest border border-sky-200 dark:border-sky-800">CORPORATE</span>
            </div>
            <div className="flex flex-wrap items-center gap-4 text-slate-500 dark:text-slate-400 font-medium">
              <div className="flex items-center gap-1.5 bg-slate-50 dark:bg-slate-800/50 px-3 py-1 rounded-lg border border-slate-100 dark:border-slate-700">
                <Target size={16} className="text-slate-400" />
                <span className="text-sm">{industry}</span>
              </div>
              <div className="flex items-center gap-1.5 bg-slate-50 dark:bg-slate-800/50 px-3 py-1 rounded-lg border border-slate-100 dark:border-slate-700">
                <MapPin size={16} className="text-slate-400" />
                <span className="text-sm">{location}</span>
              </div>
              <div className="flex items-center gap-1.5 bg-slate-50 dark:bg-slate-800/50 px-3 py-1 rounded-lg border border-slate-100 dark:border-slate-700">
                <Clock size={16} className="text-slate-400" />
                <span className="text-sm">Est. {founded}</span>
              </div>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-8 pt-4">
          <div className="space-y-5 p-6 bg-slate-50/50 dark:bg-slate-800/30 rounded-2xl border border-slate-100 dark:border-slate-700">
            <RiskMeter score={riskScore} label="Overall Risk Score" />
            <RiskMeter score={healthScore} label="Financial Health Score" />
          </div>
          
          <div className="flex flex-col justify-center gap-4 bg-slate-50/50 dark:bg-slate-800/30 p-6 rounded-2xl border border-slate-100 dark:border-slate-700">
             <div className="flex items-center justify-between border-b border-slate-200 dark:border-slate-700 pb-4">
               <span className="text-xs font-bold text-slate-500 dark:text-slate-400 uppercase tracking-widest">Growth Trend</span>
               <div className="flex items-center gap-1 text-emerald-600 dark:text-emerald-400 font-black">
                 <TrendingUp size={16} />
                 <span>+12.5%</span>
               </div>
             </div>
             <div className="flex items-center justify-between pt-2">
               <span className="text-xs font-bold text-slate-500 dark:text-slate-400 uppercase tracking-widest">Asset Liquidity</span>
               <span className="text-sm font-black text-slate-800 dark:text-slate-200">VERY HIGH</span>
             </div>
          </div>
        </div>
      </div>

      <div className="w-full md:w-80 flex flex-col gap-5 z-10">
        <div className={cn(
          "flex-1 rounded-3xl p-8 flex flex-col items-center justify-center text-center gap-4 border-2 transition-transform hover:scale-[1.02] duration-300",
          isApproved 
            ? "bg-emerald-50 dark:bg-emerald-900/10 border-emerald-100 dark:border-emerald-900/30 shadow-xl shadow-emerald-100/50 dark:shadow-none" 
            : "bg-rose-50 dark:bg-rose-900/10 border-rose-100 dark:border-rose-900/30 shadow-xl shadow-rose-100/50 dark:shadow-none"
        )}>
          <div className={cn(
            "w-20 h-20 rounded-full flex items-center justify-center shadow-2xl transition-transform hover:rotate-12 duration-500",
            isApproved 
              ? "bg-emerald-500 text-white shadow-emerald-200 dark:shadow-none" 
              : "bg-rose-500 text-white shadow-rose-200 dark:shadow-none"
          )}>
            {isApproved ? <ShieldCheck size={44} /> : <ShieldAlert size={44} />}
          </div>
          <div>
            <div className={cn(
              "text-sm font-black uppercase tracking-[0.2em] mb-1",
              isApproved ? "text-emerald-600 dark:text-emerald-400" : "text-rose-600 dark:text-rose-400"
            )}>
              Decision Status
            </div>
            <div className={cn(
              "text-4xl font-black tracking-tight",
              isApproved ? "text-emerald-700 dark:text-emerald-300" : "text-rose-700 dark:text-rose-300"
            )}>
              {loanDecision}
            </div>
          </div>
        </div>

        <div className="bg-sky-600 dark:bg-sky-700 rounded-3xl p-8 text-white flex flex-col gap-4 shadow-xl shadow-sky-200 dark:shadow-none hover:shadow-sky-300 dark:hover:shadow-sky-900/50 transition-all cursor-pointer group/card overflow-hidden relative">
          <div className="absolute top-0 right-0 p-4 transform translate-x-4 -translate-y-4 group-hover/card:translate-x-0 group-hover/card:translate-y-0 transition-transform">
            <ArrowUpRight size={28} className="text-sky-300" />
          </div>
          <div className="text-sm font-black text-sky-200 uppercase tracking-[0.2em]">Risk Rating</div>
          <div className="text-6xl font-black tracking-tighter group-hover/card:scale-110 transition-transform duration-500">
            {riskRating}
          </div>
          <div className="text-xs font-bold text-sky-300 uppercase tracking-widest bg-white/10 px-3 py-1.5 rounded-full w-fit">Low Risk Probability</div>
        </div>
      </div>
    </motion.div>
  );
}

