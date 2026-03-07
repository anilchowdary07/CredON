'use client';

import React, { useRef, useEffect } from 'react';
import * as d3 from 'd3';
import { Network, Zap, MousePointer2 } from 'lucide-react';
import { motion } from 'framer-motion';
import { useTheme } from 'next-themes';

interface Node extends d3.SimulationNodeDatum {
  id: string;
  type: 'company' | 'gst';
  suspicious?: boolean;
}

interface Link extends d3.SimulationLinkDatum<Node> {
  value: number;
}

const data = {
  nodes: [
    { id: 'Target Co', type: 'company', suspicious: false },
    { id: 'GST-001', type: 'gst', suspicious: true },
    { id: 'GST-002', type: 'gst', suspicious: false },
    { id: 'GST-003', type: 'gst', suspicious: false },
    { id: 'Shell Corp A', type: 'company', suspicious: true },
    { id: 'Shell Corp B', type: 'company', suspicious: true },
    { id: 'Supplier X', type: 'company', suspicious: false },
    { id: 'Supplier Y', type: 'company', suspicious: false },
  ] as Node[],
  links: [
    { source: 'Target Co', target: 'GST-001', value: 5 },
    { source: 'GST-001', target: 'Shell Corp A', value: 8 },
    { source: 'Shell Corp A', target: 'Shell Corp B', value: 3 },
    { source: 'Shell Corp B', target: 'Target Co', value: 10 },
    { source: 'Target Co', target: 'GST-002', value: 2 },
    { source: 'GST-002', target: 'Supplier X', value: 4 },
    { source: 'Target Co', target: 'GST-003', value: 3 },
    { source: 'GST-003', target: 'Supplier Y', value: 6 },
  ] as Link[],
};

export function CircularTradeGraph() {
  const svgRef = useRef<SVGSVGElement>(null);
  const { theme } = useTheme();
  const isDark = theme === 'dark';

  useEffect(() => {
    if (!svgRef.current) return;

    const width = 800;
    const height = 500;

    const svg = d3.select(svgRef.current)
      .attr('viewBox', [0, 0, width, height]);

    svg.selectAll('*').remove();

    const simulation = d3.forceSimulation<Node>(data.nodes)
      .force('link', d3.forceLink<Node, Link>(data.links).id(d => d.id).distance(120))
      .force('charge', d3.forceManyBody().strength(-300))
      .force('center', d3.forceCenter(width / 2, height / 2));

    const link = svg.append('g')
      .selectAll('line')
      .data(data.links)
      .join('line')
      .attr('stroke', (d: any) => {
          const isSuspicious = d.source.suspicious || d.target.suspicious;
          return isSuspicious ? '#fb7185' : (isDark ? '#334155' : '#e2e8f0');
      })
      .attr('stroke-opacity', 0.6)
      .attr('stroke-width', d => Math.sqrt(d.value) * 2)
      .attr('stroke-dasharray', (d: any) => d.source.suspicious || d.target.suspicious ? '5,5' : 'none');

    const node = svg.append('g')
      .selectAll('g')
      .data(data.nodes)
      .join('g')
      .call(d3.drag<SVGGElement, Node>()
        .on('start', dragstarted)
        .on('drag', dragged)
        .on('end', dragended) as any);

      node.append('circle')
        .attr('r', d => d.type === 'company' ? 24 : 16)
        .attr('fill', d => d.suspicious ? '#f43f5e' : (d.type === 'company' ? '#0ea5e9' : '#10b981'))
        .attr('stroke', isDark ? '#1e293b' : '#fff')
        .attr('stroke-width', 3)
        .attr('class', 'shadow-lg');

    node.append('text')
      .text(d => d.id)
      .attr('x', 0)
      .attr('y', d => d.type === 'company' ? 40 : 30)
      .attr('text-anchor', 'middle')
      .attr('font-size', '12px')
      .attr('font-weight', '700')
      .attr('fill', isDark ? '#94a3b8' : '#334155')
      .attr('font-family', 'Inter, sans-serif');

    simulation.on('tick', () => {
      link
        .attr('x1', (d: any) => d.source.x)
        .attr('y1', (d: any) => d.source.y)
        .attr('x2', (d: any) => d.target.x)
        .attr('y2', (d: any) => d.target.y);

      node
        .attr('transform', d => `translate(${d.x},${d.y})`);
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

    return () => simulation.stop();
  }, [isDark]);

  return (
    <motion.div 
      initial={{ opacity: 0, scale: 0.95 }}
      whileInView={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.6 }}
      className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl p-8 shadow-xl shadow-slate-100 dark:shadow-none flex flex-col gap-6 h-full min-h-[600px] relative overflow-hidden"
    >
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="space-y-2">
          <div className="flex items-center gap-3">
             <div className="w-10 h-10 bg-sky-50 dark:bg-sky-900/30 rounded-xl flex items-center justify-center text-sky-600 dark:text-sky-400 border border-sky-100 dark:border-sky-800">
               <Network size={22} />
             </div>
             <div>
               <h2 className="text-2xl font-black text-slate-900 dark:text-white tracking-tight leading-none">Circular Trading Graph</h2>
               <p className="text-slate-500 dark:text-slate-400 text-sm font-medium mt-1">Real-time transaction relationship analysis</p>
             </div>
          </div>
        </div>

        <div className="flex items-center gap-4">
           <div className="flex items-center gap-2 bg-rose-50 dark:bg-rose-900/30 border border-rose-100 dark:border-rose-800 px-4 py-2 rounded-xl text-rose-600 dark:text-rose-400 text-xs font-black uppercase tracking-widest animate-pulse shadow-sm">
             <Zap size={14} />
             <span>Anomalies Detected</span>
           </div>
        </div>
      </div>

      <div className="flex-1 bg-slate-50/50 dark:bg-slate-800/30 rounded-2xl border border-slate-100 dark:border-slate-800 relative cursor-grab active:cursor-grabbing overflow-hidden group">
          <div className="absolute top-4 right-4 z-10 flex flex-col gap-2">
             <div className="flex items-center gap-2 bg-white/80 dark:bg-slate-900/80 backdrop-blur-md px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 shadow-sm">
               <div className="w-3 h-3 rounded-full bg-sky-600"></div>
               <span className="text-[10px] font-black text-slate-600 dark:text-slate-400 uppercase">Company</span>
             </div>
           <div className="flex items-center gap-2 bg-white/80 dark:bg-slate-900/80 backdrop-blur-md px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 shadow-sm">
             <div className="w-3 h-3 rounded-full bg-emerald-500"></div>
             <span className="text-[10px] font-black text-slate-600 dark:text-slate-400 uppercase">GST Entity</span>
           </div>
           <div className="flex items-center gap-2 bg-white/80 dark:bg-slate-900/80 backdrop-blur-md px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 shadow-sm">
             <div className="w-3 h-3 rounded-full bg-rose-500"></div>
             <span className="text-[10px] font-black text-slate-600 dark:text-slate-400 uppercase">Suspicious</span>
           </div>
        </div>

        <svg ref={svgRef} className="w-full h-full" />
        
        <div className="absolute bottom-6 left-1/2 -translate-x-1/2 opacity-0 group-hover:opacity-100 transition-opacity bg-slate-900/90 dark:bg-slate-800/90 backdrop-blur-md text-white px-6 py-2 rounded-full text-xs font-bold flex items-center gap-2 pointer-events-none border border-slate-700/50">
          <MousePointer2 size={14} />
          <span>Interactive graph — drag nodes to explore</span>
        </div>
      </div>
    </motion.div>
  );
}
