'use client';

import React from 'react';
import {
  Chart as ChartJS,
  RadialLinearScale,
  PointElement,
  LineElement,
  Filler,
  Tooltip,
  Legend,
} from 'chart.js';
import { Radar } from 'react-chartjs-2';
import { motion } from 'framer-motion';
import { ShieldAlert, TrendingUp, Info } from 'lucide-react';
import { useTheme } from 'next-themes';
import { SubScores } from '@/lib/api';

ChartJS.register(
  RadialLinearScale,
  PointElement,
  LineElement,
  Filler,
  Tooltip,
  Legend
);

interface RiskRadarProps {
  subScores?: SubScores;
}

export function RiskRadar({ subScores }: RiskRadarProps) {
  const { theme } = useTheme();
  const isDark = theme === 'dark';

  // Convert health scores to risk values (higher = more risk)
  const riskValues = subScores
    ? [
        Math.round(100 - subScores.financial_health),  // Financial Risk
        Math.round(100 - subScores.operational),        // Operational Risk
        Math.round(100 - subScores.legal),              // Legal Risk
        Math.round(100 - subScores.sector),             // Sector Risk
        Math.round(subScores.fraud_risk),               // Fraud Risk (already risk, not score)
      ]
    : [15, 25, 10, 45, 5];

  const riskLabels = ['Financial Risk', 'Operational Risk', 'Legal Risk', 'Sector Risk', 'Fraud Risk'];
  const maxRiskIdx = riskValues.indexOf(Math.max(...riskValues));
  const minRiskIdx = riskValues.indexOf(Math.min(...riskValues));
  const highestRiskLabel = riskLabels[maxRiskIdx];
  const lowestRiskLabel = riskLabels[minRiskIdx];

  const options = {
    scales: {
      r: {
        angleLines: {
          display: true,
          color: isDark ? 'rgba(148, 163, 184, 0.2)' : 'rgba(203, 213, 225, 0.5)',
        },
        grid: {
          color: isDark ? 'rgba(148, 163, 184, 0.2)' : 'rgba(203, 213, 225, 0.5)',
        },
        suggestedMin: 0,
        suggestedMax: 100,
        ticks: {
          stepSize: 20,
          display: false,
        },
        pointLabels: {
          font: {
            family: 'Inter',
            size: 13,
            weight: 'bold' as const,
          },
          color: isDark ? '#94a3b8' : '#64748b',
          padding: 20,
        },
      },
    },
    plugins: {
      legend: {
        display: false,
      },
      tooltip: {
        backgroundColor: isDark ? '#0f172a' : '#1e293b',
        titleFont: {
          size: 14,
          weight: 'bold' as const,
        },
        bodyFont: {
          size: 13,
        },
        padding: 12,
        cornerRadius: 12,
        displayColors: false,
      },
    },
    maintainAspectRatio: false,
  };

  const data = {
    labels: riskLabels,
    datasets: [
        {
          label: 'Risk Level',
          data: riskValues,
          backgroundColor: isDark ? 'rgba(14, 165, 233, 0.3)' : 'rgba(14, 165, 233, 0.15)',
          borderColor: 'rgba(14, 165, 233, 1)',
          borderWidth: 3,
          pointBackgroundColor: 'rgba(14, 165, 233, 1)',
          pointBorderColor: isDark ? '#1e293b' : '#fff',
          pointHoverBackgroundColor: isDark ? '#1e293b' : '#fff',
          pointHoverBorderColor: 'rgba(14, 165, 233, 1)',
          pointRadius: 6,
          pointHoverRadius: 8,
        },
    ],
  };

  return (
    <motion.div 
      initial={{ opacity: 0, scale: 0.95 }}
      whileInView={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.6 }}
      className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl p-8 shadow-xl shadow-slate-100 dark:shadow-none flex flex-col gap-8 h-full min-h-[500px] relative overflow-hidden"
    >
        <div className="absolute top-0 right-0 p-8">
          <div className="w-12 h-12 bg-sky-50 dark:bg-sky-900/30 rounded-2xl flex items-center justify-center text-sky-600 dark:text-sky-400 shadow-sm border border-sky-100 dark:border-sky-800 hover:rotate-6 transition-transform">
            <ShieldAlert size={24} />
          </div>
        </div>
      
      <div className="space-y-2">
        <h2 className="text-2xl font-black text-slate-900 dark:text-white tracking-tight">Risk Radar</h2>
        <p className="text-slate-500 dark:text-slate-400 text-sm font-medium">Holistic risk assessment across key metrics</p>
      </div>

      <div className="flex-1 relative min-h-[300px]">
        <Radar data={data} options={options} />
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="bg-slate-50 dark:bg-slate-800/50 p-4 rounded-2xl border border-slate-100 dark:border-slate-700 group hover:border-sky-200 dark:hover:border-sky-800 transition-colors">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-widest">Highest Risk</span>
            <TrendingUp size={14} className="text-rose-500" />
          </div>
          <div className="text-lg font-black text-slate-800 dark:text-slate-200">{highestRiskLabel.replace(' Risk', '')}</div>
          <div className="text-xs font-bold text-rose-500 mt-1">{riskValues[maxRiskIdx]}% EXPOSURE</div>
        </div>
        <div className="bg-slate-50 dark:bg-slate-800/50 p-4 rounded-2xl border border-slate-100 dark:border-slate-700 group hover:border-sky-200 dark:hover:border-sky-800 transition-colors">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-widest">Safest Area</span>
            <ShieldAlert size={14} className="text-emerald-500" />
          </div>
          <div className="text-lg font-black text-slate-800 dark:text-slate-200">{lowestRiskLabel.replace(' Risk', '')}</div>
          <div className="text-xs font-bold text-emerald-500 mt-1">{100 - riskValues[minRiskIdx]}% SECURE</div>
        </div>
      </div>
    </motion.div>
  );
}
