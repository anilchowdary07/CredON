'use client';

import React, { useState } from 'react';
import { 
  LayoutDashboard, 
  Building2, 
  FileText, 
  Network, 
  Search, 
  FileCheck,
  ChevronLeft,
  ChevronRight
} from 'lucide-react';
import { cn } from '@/lib/utils';

const sidebarItems = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'company', label: 'Company Analysis', icon: Building2 },
  { id: 'reports', label: 'Agent Reports', icon: FileText },
  { id: 'risk', label: 'Risk Graph', icon: Network },
  { id: 'evidence', label: 'Evidence Explorer', icon: Search },
  { id: 'cam', label: 'CAM Report', icon: FileCheck },
];

export function Sidebar({ activeTab, setActiveTab }: { activeTab: string, setActiveTab: (id: string) => void }) {
  const [collapsed, setCollapsed] = useState(false);

  return (
      <div className={cn(
        "h-screen bg-white dark:bg-slate-900 border-r border-slate-200 dark:border-slate-800 transition-all duration-300 flex flex-col sticky top-0 z-50 shadow-sm",
        collapsed ? "w-20" : "w-64"
      )}>
      <div className="p-6 flex items-center justify-between">
        {!collapsed && (
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-sky-600 rounded-lg flex items-center justify-center shadow-lg shadow-sky-500/20">
              <span className="text-white font-bold text-xl">I</span>
            </div>
            <span className="font-bold text-xl text-slate-800 dark:text-slate-100 tracking-tight">Intelli-Credit</span>
          </div>
        )}
        <button 
          onClick={() => setCollapsed(!collapsed)}
          className="p-1.5 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-500 dark:text-slate-400 transition-colors"
        >
          {collapsed ? <ChevronRight size={20} /> : <ChevronLeft size={20} />}
        </button>
      </div>

      <nav className="flex-1 px-4 py-4 space-y-2">
        {sidebarItems.map((item) => (
          <button
            key={item.id}
            onClick={() => setActiveTab(item.id)}
            className={cn(
              "w-full flex items-center gap-3 p-3 rounded-xl transition-all duration-200 group",
              activeTab === item.id 
                ? "bg-sky-50 dark:bg-sky-900/30 text-sky-600 dark:text-sky-400 font-semibold shadow-sm shadow-sky-100 dark:shadow-none" 
                : "text-slate-600 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800/50 hover:text-slate-900 dark:hover:text-slate-200"
            )}
          >
            <item.icon size={22} className={cn(
              "min-w-[22px]",
              activeTab === item.id ? "text-sky-600 dark:text-sky-400" : "text-slate-400 dark:text-slate-500 group-hover:text-slate-600 dark:group-hover:text-slate-300"
            )} />
            {!collapsed && <span className="truncate">{item.label}</span>}
          </button>
        ))}
      </nav>

      <div className="p-4 border-t border-slate-100 dark:border-slate-800">
        <div className={cn(
          "flex items-center gap-3",
          collapsed ? "justify-center" : ""
        )}>
          <div className="w-10 h-10 rounded-full bg-slate-200 dark:bg-slate-800 border-2 border-white dark:border-slate-800 shadow-sm overflow-hidden">
            <img src="https://api.dicebear.com/7.x/avataaars/svg?seed=Felix" alt="User" />
          </div>
          {!collapsed && (
            <div className="flex flex-col">
              <span className="text-sm font-semibold text-slate-800 dark:text-slate-200">Alex Rivera</span>
              <span className="text-xs text-slate-500 dark:text-slate-500">Credit Analyst</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
