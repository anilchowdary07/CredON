'use client';

import React, { useState, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  X,
  UploadCloud,
  FileText,
  Zap,
  Loader2,
  CheckCircle2,
  AlertCircle,
  Building2,
} from 'lucide-react';
import { AnalysisStatus } from '@/hooks/useAnalysis';

interface UploadModalProps {
  isOpen: boolean;
  onClose: () => void;
  status: AnalysisStatus;
  progress: string;
  error: string | null;
  onRunDemo: () => void;
  onUploadAndAnalyze: (companyName: string, files: File[]) => void;
}

export function UploadModal({
  isOpen,
  onClose,
  status,
  progress,
  error,
  onRunDemo,
  onUploadAndAnalyze,
}: UploadModalProps) {
  const [companyName, setCompanyName] = useState('');
  const [files, setFiles] = useState<File[]>([]);
  const [dragging, setDragging] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const isActive = status === 'loading' || status === 'analyzing';

  // Close and reset when analysis completes
  const handleClose = () => {
    if (isActive) return;
    setFiles([]);
    setCompanyName('');
    onClose();
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragging(false);
    const dropped = Array.from(e.dataTransfer.files).filter(f =>
      ['.pdf', '.csv', '.json'].some(ext => f.name.toLowerCase().endsWith(ext))
    );
    setFiles(prev => [...prev, ...dropped]);
  };

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    const picked = Array.from(e.target.files ?? []);
    setFiles(prev => [...prev, ...picked]);
  };

  const removeFile = (idx: number) => setFiles(prev => prev.filter((_, i) => i !== idx));

  const handleSubmit = () => {
    if (!companyName.trim()) return;
    onUploadAndAnalyze(companyName.trim(), files);
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <>
          {/* Backdrop */}
          <motion.div
            key="backdrop"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={handleClose}
            className="fixed inset-0 bg-black/40 backdrop-blur-sm z-50"
          />

          {/* Modal */}
          <motion.div
            key="modal"
            initial={{ opacity: 0, y: 40, scale: 0.97 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 20, scale: 0.97 }}
            transition={{ type: 'spring', stiffness: 300, damping: 30 }}
            className="fixed left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2 z-50 w-full max-w-xl"
          >
            <div className="bg-white dark:bg-slate-900 rounded-[2rem] shadow-2xl shadow-sky-200/30 dark:shadow-black/50 border border-slate-200 dark:border-slate-800 overflow-hidden">
              {/* Header */}
              <div className="flex items-center justify-between px-8 pt-8 pb-6 border-b border-slate-100 dark:border-slate-800">
                <div>
                  <h2 className="text-2xl font-black text-slate-900 dark:text-white tracking-tight">
                    Analyse a Company
                  </h2>
                  <p className="text-sm text-slate-500 dark:text-slate-400 mt-1 font-medium">
                    Upload documents or run the built-in demo
                  </p>
                </div>
                <button
                  onClick={handleClose}
                  disabled={isActive}
                  className="p-2 rounded-xl text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors disabled:opacity-40"
                >
                  <X size={20} />
                </button>
              </div>

              {/* Body */}
              <div className="p-8 space-y-6">
                {/* Status panel */}
                {(isActive || status === 'done' || error) && (
                  <div
                    className={`rounded-2xl px-5 py-4 flex items-start gap-4 ${
                      error
                        ? 'bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800'
                        : status === 'done'
                        ? 'bg-emerald-50 dark:bg-emerald-900/20 border border-emerald-200 dark:border-emerald-800'
                        : 'bg-sky-50 dark:bg-sky-900/20 border border-sky-200 dark:border-sky-800'
                    }`}
                  >
                    {error ? (
                      <AlertCircle size={20} className="text-red-500 mt-0.5 shrink-0" />
                    ) : status === 'done' ? (
                      <CheckCircle2 size={20} className="text-emerald-500 mt-0.5 shrink-0" />
                    ) : (
                      <Loader2 size={20} className="text-sky-500 mt-0.5 shrink-0 animate-spin" />
                    )}
                    <p
                      className={`text-sm font-semibold ${
                        error
                          ? 'text-red-700 dark:text-red-400'
                          : status === 'done'
                          ? 'text-emerald-700 dark:text-emerald-400'
                          : 'text-sky-700 dark:text-sky-400'
                      }`}
                    >
                      {error ?? (status === 'done' ? 'Analysis complete! Close to view results.' : progress)}
                    </p>
                  </div>
                )}

                {/* Demo shortcut */}
                <button
                  onClick={onRunDemo}
                  disabled={isActive}
                  className="w-full flex items-center gap-4 p-5 rounded-2xl border-2 border-dashed border-emerald-300 dark:border-emerald-700 bg-emerald-50 dark:bg-emerald-900/20 hover:bg-emerald-100 dark:hover:bg-emerald-900/30 text-left transition-all group disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <div className="w-12 h-12 rounded-xl bg-emerald-500 flex items-center justify-center shrink-0 group-hover:scale-110 transition-transform">
                    <Zap size={22} className="text-white" />
                  </div>
                  <div>
                    <p className="font-black text-slate-900 dark:text-white text-sm">
                      Load Demo — ABC Steel Pvt Ltd
                    </p>
                    <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5 font-medium">
                      Indian steel company with pre-loaded GST, bank & transaction data
                    </p>
                  </div>
                </button>

                <div className="flex items-center gap-3">
                  <div className="flex-1 h-px bg-slate-200 dark:bg-slate-800" />
                  <span className="text-xs text-slate-400 font-bold uppercase tracking-widest">
                    or upload your own
                  </span>
                  <div className="flex-1 h-px bg-slate-200 dark:bg-slate-800" />
                </div>

                {/* Company Name */}
                <div>
                  <label className="text-xs font-black text-slate-500 dark:text-slate-400 uppercase tracking-widest mb-2 block">
                    Company Name
                  </label>
                  <div className="flex items-center gap-3 border border-slate-200 dark:border-slate-700 rounded-2xl px-4 py-3 bg-slate-50 dark:bg-slate-800/50 focus-within:ring-2 focus-within:ring-sky-500/20 focus-within:border-sky-500 transition-all">
                    <Building2 size={18} className="text-slate-400" />
                    <input
                      type="text"
                      placeholder="e.g. Reliance Industries Ltd"
                      value={companyName}
                      onChange={e => setCompanyName(e.target.value)}
                      disabled={isActive}
                      className="flex-1 bg-transparent text-sm text-slate-900 dark:text-white placeholder:text-slate-400 focus:outline-none font-medium disabled:opacity-50"
                    />
                  </div>
                </div>

                {/* Drop Zone */}
                <div
                  onDragOver={e => { e.preventDefault(); setDragging(true); }}
                  onDragLeave={() => setDragging(false)}
                  onDrop={handleDrop}
                  onClick={() => !isActive && fileInputRef.current?.click()}
                  className={`border-2 border-dashed rounded-2xl p-6 text-center cursor-pointer transition-all ${
                    dragging
                      ? 'border-sky-400 bg-sky-50 dark:bg-sky-900/20'
                      : 'border-slate-200 dark:border-slate-700 hover:border-sky-300 dark:hover:border-sky-700 hover:bg-slate-50 dark:hover:bg-slate-800/30'
                  } ${isActive ? 'pointer-events-none opacity-40' : ''}`}
                >
                  <UploadCloud size={28} className="mx-auto text-slate-400 mb-2" />
                  <p className="text-sm font-semibold text-slate-600 dark:text-slate-400">
                    Drop PDFs, CSVs or JSON files here
                  </p>
                  <p className="text-xs text-slate-400 mt-1">or click to browse</p>
                  <input
                    ref={fileInputRef}
                    type="file"
                    multiple
                    accept=".pdf,.csv,.json"
                    className="hidden"
                    onChange={handleFileInput}
                  />
                </div>

                {/* File List */}
                {files.length > 0 && (
                  <div className="space-y-2 max-h-36 overflow-y-auto">
                    {files.map((f, i) => (
                      <div
                        key={i}
                        className="flex items-center gap-3 px-4 py-3 bg-slate-50 dark:bg-slate-800/50 rounded-xl border border-slate-100 dark:border-slate-800"
                      >
                        <FileText size={16} className="text-sky-500 shrink-0" />
                        <span className="text-xs font-semibold text-slate-700 dark:text-slate-300 flex-1 truncate">
                          {f.name}
                        </span>
                        <button
                          onClick={() => removeFile(i)}
                          className="text-slate-400 hover:text-red-500 transition-colors"
                        >
                          <X size={14} />
                        </button>
                      </div>
                    ))}
                  </div>
                )}

                {/* Submit */}
                <button
                  onClick={handleSubmit}
                  disabled={isActive || !companyName.trim()}
                  className="w-full flex items-center justify-center gap-3 bg-slate-900 dark:bg-sky-600 hover:bg-sky-600 dark:hover:bg-sky-700 text-white py-4 rounded-2xl font-black text-sm uppercase tracking-widest transition-all shadow-xl shadow-sky-200/30 dark:shadow-none disabled:opacity-40 disabled:cursor-not-allowed"
                >
                  {isActive ? (
                    <Loader2 size={18} className="animate-spin" />
                  ) : (
                    <Zap size={18} />
                  )}
                  {isActive ? 'Analysing…' : 'Run Analysis'}
                </button>
              </div>
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
}
