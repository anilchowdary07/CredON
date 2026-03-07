'use client';

import React, { useState, useEffect, useRef } from 'react';
import * as d3 from 'd3';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Network, 
  Search, 
  ZoomIn, 
  ZoomOut, 
  RefreshCcw, 
  AlertTriangle, 
  CheckCircle,
  Building2,
  ArrowRight,
  Info,
  Maximize2
} from 'lucide-react';
import { cn } from '@/lib/utils';
import { useTheme } from 'next-themes';

const graphData = {
  nodes: [
    { id: 'TechGlobal', type: 'target', label: 'TechGlobal Corp', risk: 'low' },
    { id: 'Node-1', type: 'vendor', label: 'Alpha Supplies LLC', risk: 'low' },
    { id: 'Node-2', type: 'vendor', label: 'Beta Cloud Serv.', risk: 'medium' },
    { id: 'Node-3', type: 'customer', label: 'Global Tech Corp', risk: 'low' },
    { id: 'Node-4', type: 'customer', label: 'Innovate SA', risk: 'low' },
    { id: 'Node-5', type: 'shell', label: 'Z-Global Trading', risk: 'high' },
    { id: 'Node-6', type: 'vendor', label: 'Swift Logistics', risk: 'low' },
    { id: 'Node-7', type: 'shell', label: 'Omega Ltd (BVI)', risk: 'high' },
    { id: 'Node-8', type: 'customer', label: 'Future Devs Inc', risk: 'low' },
    { id: 'Node-9', type: 'vendor', label: 'Raw Materials Ltd', risk: 'medium' },
  ],
  links: [
    { source: 'TechGlobal', target: 'Node-1', value: 450000, type: 'payment' },
    { source: 'Node-2', target: 'TechGlobal', value: 120000, type: 'payment' },
    { source: 'TechGlobal', target: 'Node-3', value: 980000, type: 'receivable' },
    { source: 'TechGlobal', target: 'Node-4', value: 550000, type: 'receivable' },
    { source: 'Node-5', target: 'Node-2', value: 300000, type: 'suspicious' },
    { source: 'Node-7', target: 'Node-5', value: 250000, type: 'suspicious' },
    { source: 'TechGlobal', target: 'Node-5', value: 150000, type: 'suspicious' },
    { source: 'TechGlobal', target: 'Node-6', value: 220000, type: 'payment' },
    { source: 'Node-8', target: 'TechGlobal', value: 420000, type: 'receivable' },
    { source: 'Node-9', target: 'TechGlobal', value: 180000, type: 'payment' },
  ]
};

export function RiskGraphView() {
  const svgRef = useRef<SVGSVGElement>(null);
  const [selectedNode, setSelectedNode] = useState<any>(null);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const { theme } = useTheme();
  const isDark = theme === 'dark';

  useEffect(() => {
    if (!svgRef.current) return;

    const width = 1000;
    const height = 700;
    const svg = d3.select(svgRef.current);
    svg.selectAll('*').remove();

    const g = svg.append('g');

    const zoom = d3.zoom().on('zoom', (event) => {
      g.attr('transform', event.transform);
    });

    svg.call(zoom as any);

    const simulation = d3.forceSimulation(graphData.nodes as any)
      .force('link', d3.forceLink(graphData.links).id((d: any) => d.id).distance(200))
      .force('charge', d3.forceManyBody().strength(-800))
      .force('center', d3.forceCenter(width / 2, height / 2))
      .force('collision', d3.forceCollide().radius(80));

    const link = g.append('g')
      .selectAll('line')
      .data(graphData.links)
      .join('line')
      .attr('stroke-width', (d: any) => Math.sqrt(d.value) / 100)
      .attr('stroke', (d: any) => d.type === 'suspicious' ? '#f43f5e' : (isDark ? '#334155' : '#e2e8f0'))
      .attr('stroke-opacity', 0.6)
      .attr('stroke-dasharray', (d: any) => d.type === 'suspicious' ? '5,5' : '0');

    const node = g.append('g')
      .selectAll('g')
      .data(graphData.nodes)
      .join('g')
      .call(d3.drag()
        .on('start', dragstarted)
        .on('drag', dragged)
        .on('end', dragended) as any)
      .on('click', (event, d) => {
        setSelectedNode(d);
        event.stopPropagation();
      });

    node.append('circle')
      .attr('r', (d: any) => d.type === 'target' ? 40 : 30)
      .attr('fill', (d: any) => {
        if (d.type === 'target') return '#0ea5e9';
        if (d.risk === 'high') return '#f43f5e';
        if (d.risk === 'medium') return '#fbbf24';
        return '#10b981';
      })
      .attr('fill-opacity', 0.8)
      .attr('stroke', isDark ? '#1e293b' : '#fff')
      .attr('stroke-width', 4)
      .attr('class', 'shadow-xl cursor-pointer hover:brightness-110 transition-all');

    node.append('text')
      .text((d: any) => d.label)
      .attr('x', 0)
      .attr('y', (d: any) => d.type === 'target' ? 55 : 45)
      .attr('text-anchor', 'middle')
      .attr('fill', isDark ? '#94a3b8' : '#475569')
      .attr('font-size', '11px')
      .attr('font-weight', '600')
      .attr('class', 'pointer-events-none uppercase tracking-tight');

    simulation.on('tick', () => {
      link
        .attr('x1', (d: any) => d.source.x)
        .attr('y1', (d: any) => d.source.y)
        .attr('x2', (d: any) => d.target.x)
        .attr('y2', (d: any) => d.target.y);

      node.attr('transform', (d: any) => `translate(${d.x},${d.y})`);
    });

    function dragstarted(event: any) {
      if (!event.active) simulation.alphaTarget(0.3).restart();
      event.subject.fx = event.subject.x;
      event.subject.fy = event.subject.y;
    }

    function dragged(event: any) {
      event.subject.fx = event.x;
      event.subject.fy = event.y;
    }

    function dragended(event: any) {
      if (!event.active) simulation.alphaTarget(0);
      event.subject.fx = null;
      event.subject.fy = null;
    }

    svg.on('click', () => setSelectedNode(null));

    return () => simulation.stop();
  }, [isRefreshing, isDark]);

  return (
    <div className="h-[calc(100vh-140px)] flex flex-col space-y-6 animate-in fade-in duration-500">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 dark:border-slate-800 pb-6">
        <div>
           <h2 className="text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-3 tracking-tight">
              <Network className="text-sky-500" />
              Circular Trade Network
           </h2>
           <p className="text-slate-500 dark:text-slate-400 font-medium text-sm">Interactive transaction relationship graph identifying potential trade anomalies.</p>
        </div>
        <div className="flex items-center gap-3">
           <div className="flex items-center gap-2 bg-rose-50 dark:bg-rose-900/30 px-4 py-2 rounded-xl border border-rose-100 dark:border-rose-800 text-rose-600 dark:text-rose-400">
              <AlertTriangle size={18} />
              <span className="text-[10px] font-bold uppercase tracking-widest">3 Suspicious Loops Detected</span>
           </div>
           <button 
             onClick={() => {
               setIsRefreshing(true);
               setTimeout(() => setIsRefreshing(false), 500);
             }}
             className="p-2.5 bg-white dark:bg-slate-900 border border-slate-100 dark:border-slate-800 rounded-xl hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors shadow-sm"
           >
             <RefreshCcw size={20} className={cn("text-slate-600 dark:text-slate-400", isRefreshing && "animate-spin")} />
           </button>
        </div>
      </div>

      <div className="flex-1 flex flex-col lg:flex-row gap-8 relative overflow-hidden bg-white dark:bg-slate-900 rounded-3xl border border-slate-100 dark:border-slate-800 shadow-sm">
         <div className="flex-1 relative cursor-grab active:cursor-grabbing">
            <svg 
              ref={svgRef} 
              viewBox="0 0 1000 700" 
              className="w-full h-full"
            />
            
            <div className="absolute bottom-6 right-6 flex flex-col gap-2">
               <button className="p-2.5 bg-white dark:bg-slate-800 rounded-xl shadow-md border border-slate-100 dark:border-slate-700 text-slate-400 hover:text-sky-500 transition-colors"><ZoomIn size={20} /></button>
               <button className="p-2.5 bg-white dark:bg-slate-800 rounded-xl shadow-md border border-slate-100 dark:border-slate-700 text-slate-400 hover:text-sky-500 transition-colors"><ZoomOut size={20} /></button>
            </div>

            <div className="absolute top-6 left-6 bg-white/80 dark:bg-slate-900/80 backdrop-blur-md p-6 rounded-2xl border border-slate-100 dark:border-slate-800 shadow-xl max-w-xs hidden sm:block">
               <h4 className="text-[10px] font-bold uppercase tracking-widest text-slate-400 dark:text-slate-500 mb-4">Legend</h4>
               <div className="space-y-3">
                  <div className="flex items-center gap-3">
                     <div className="w-3 h-3 rounded-full bg-sky-500"></div>
                     <span className="text-xs font-semibold text-slate-600 dark:text-slate-400">Target Entity</span>
                  </div>
                  <div className="flex items-center gap-3">
                     <div className="w-3 h-3 rounded-full bg-emerald-500"></div>
                     <span className="text-xs font-semibold text-slate-600 dark:text-slate-400">Trusted Partner</span>
                  </div>
                  <div className="flex items-center gap-3">
                     <div className="w-3 h-3 rounded-full bg-rose-500"></div>
                     <span className="text-xs font-semibold text-slate-600 dark:text-slate-400">High Risk / Shell</span>
                  </div>
                  <div className="pt-2 mt-2 border-t border-slate-100 dark:border-slate-800">
                     <div className="flex items-center gap-3">
                        <div className="w-6 h-0.5 bg-rose-400 border-dashed border-t border-rose-400"></div>
                        <span className="text-xs font-semibold text-slate-600 dark:text-slate-400">Suspicious Link</span>
                     </div>
                  </div>
               </div>
            </div>
         </div>

         <AnimatePresence>
            {selectedNode && (
              <motion.div
                initial={{ x: 400 }}
                animate={{ x: 0 }}
                exit={{ x: 400 }}
                className="w-full lg:w-96 bg-white dark:bg-slate-900 border-t lg:border-t-0 lg:border-l border-slate-100 dark:border-slate-800 p-8 shadow-2xl overflow-y-auto z-20"
              >
                <div className="flex items-start justify-between mb-8">
                   <div className={cn(
                     "w-14 h-14 rounded-2xl flex items-center justify-center text-white shadow-lg",
                     selectedNode.risk === 'high' ? 'bg-rose-500 shadow-rose-100 dark:shadow-none' : 'bg-slate-900 dark:bg-sky-600 shadow-slate-100 dark:shadow-none'
                   )}>
                      <Building2 size={28} />
                   </div>
                   <div className={cn(
                     "px-3 py-1 rounded-full text-[10px] font-bold uppercase tracking-widest",
                     selectedNode.risk === 'high' ? 'bg-rose-50 dark:bg-rose-900/30 text-rose-600 dark:text-rose-400' : 'bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400'
                   )}>
                      {selectedNode.risk} risk
                   </div>
                </div>

                <h3 className="text-xl font-bold text-slate-900 dark:text-white tracking-tight mb-2">{selectedNode.label}</h3>
                <p className="text-slate-400 dark:text-slate-500 font-bold mb-8 uppercase text-[10px] tracking-widest">{selectedNode.type}</p>

                <div className="space-y-6">
                   <div className="p-4 bg-slate-50 dark:bg-slate-800 rounded-xl border border-slate-100 dark:border-slate-700">
                      <div className="flex items-center gap-2 text-slate-400 dark:text-slate-500 mb-2">
                         <Info size={14} />
                         <span className="text-[10px] font-bold uppercase tracking-widest">Entity Metadata</span>
                      </div>
                      <p className="text-xs font-medium text-slate-600 dark:text-slate-400 leading-relaxed">
                         Registered in {selectedNode.risk === 'high' ? 'Tortola, BVI' : 'California, USA'}. 
                         {selectedNode.risk === 'high' ? ' Shared director with 4 other high-risk entities.' : ' Long-standing industry reputation.'}
                      </p>
                   </div>

                   <div className="space-y-3">
                      <h4 className="text-[10px] font-bold uppercase tracking-widest text-slate-400 dark:text-slate-500">Transaction History</h4>
                      {[
                        { date: '2026-02-14', amount: '$45,000', type: 'Credit' },
                        { date: '2026-01-22', amount: '$120,000', type: 'Debit' },
                        { date: '2025-12-05', amount: '$8,000', type: 'Credit' },
                      ].map((tx, i) => (
                        <div key={i} className="flex items-center justify-between p-3 bg-white dark:bg-slate-800 border border-slate-100 dark:border-slate-700 rounded-xl">
                           <span className="text-xs font-semibold text-slate-400 dark:text-slate-500">{tx.date}</span>
                           <span className={cn("text-xs font-bold", tx.type === 'Credit' ? 'text-emerald-600 dark:text-emerald-400' : 'text-slate-900 dark:text-slate-200')}>{tx.amount}</span>
                        </div>
                      ))}
                   </div>
                </div>

                <button className="w-full mt-10 bg-slate-900 dark:bg-sky-600 text-white py-3.5 rounded-xl font-bold text-[10px] uppercase tracking-widest hover:bg-sky-600 dark:hover:bg-sky-700 transition-colors flex items-center justify-center gap-3 shadow-lg">
                   Full Audit Trail
                   <ArrowRight size={14} />
                </button>
              </motion.div>
            )}
         </AnimatePresence>
      </div>
    </div>
  );
}
