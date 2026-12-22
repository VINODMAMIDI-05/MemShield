import React from 'react';
import {
  ShieldCheck,
  ArrowRight,
  Lock,
  Landmark,
  Brain,
  BarChart3,
  Sparkles,
  FileJson,
} from 'lucide-react';

interface DataFlowBannerProps {
  totalProtected?: number;
  totalBlocked?: number;
  totalRequests?: number;
  connected?: boolean;
}

export const DataFlowBanner: React.FC<DataFlowBannerProps> = ({
  totalProtected = 0,
  totalBlocked = 0,
  totalRequests = 0,
  connected = false,
}) => {
  return (
    <div className="relative overflow-hidden rounded-2xl bg-gradient-to-r from-[#0B1021] via-[#0F172E] to-[#0A0E1F] border border-sky-500/20 p-6 shadow-2xl mb-8 group">
      <div className="absolute -top-24 -left-24 w-72 h-72 bg-sky-500/10 rounded-full blur-3xl pointer-events-none"></div>
      <div className="absolute -bottom-24 -right-24 w-72 h-72 bg-blue-600/10 rounded-full blur-3xl pointer-events-none"></div>

      <div className="relative z-10 flex flex-col xl:flex-row xl:items-center xl:justify-between gap-6">

        {/* Left: Core Positioning Message */}
        <div className="max-w-xl">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-sky-500/10 border border-sky-500/30 text-sky-400 text-xs font-semibold mb-3">
            <Sparkles className="w-3.5 h-3.5" />
            <span>MemShield-UPI • Destination-Aware Privacy Protection Middleware</span>
          </div>

          <h2 className="text-xl sm:text-2xl font-black text-white tracking-tight leading-snug">
            Right protection for each destination. <br />
            <span className="bg-gradient-to-r from-sky-400 via-blue-300 to-indigo-300 bg-clip-text text-transparent">
              Zero critical secrets forwarded.
            </span>
          </h2>

          <p className="text-xs sm:text-sm text-slate-300 mt-2 leading-relaxed font-normal">
            INPUT → DETECT → CLASSIFY (PL1–PL4) → DECIDE → PROTECT → ROUTE → AUDIT → DISPLAY.
            Academic proof-of-concept using dummy data only (local simulated Bank, AI, and Analytics endpoints).
          </p>

          <div className="flex flex-wrap items-center gap-3 mt-4 pt-3 border-t border-slate-800/80 text-xs font-medium">
            <div className="flex items-center gap-1.5 text-emerald-400 bg-emerald-500/10 px-2.5 py-1 rounded-lg border border-emerald-500/20">
              <ShieldCheck className="w-3.5 h-3.5" />
              <span>{totalRequests} Requests</span>
            </div>
            <div className="flex items-center gap-1.5 text-sky-400 bg-sky-500/10 px-2.5 py-1 rounded-lg border border-sky-500/20">
              <Lock className="w-3.5 h-3.5" />
              <span>{totalProtected} Protected / {totalBlocked} Blocked</span>
            </div>
            <div className={`px-2.5 py-1 rounded-lg border text-[11px] font-mono ${
              connected
                ? "text-emerald-300 bg-emerald-500/10 border-emerald-500/20"
                : "text-amber-300 bg-amber-500/10 border-amber-500/20"
            }`}>
              {connected ? "Backend Live (Temp In-Memory)" : "Offline Demo Preview"}
            </div>
          </div>
        </div>

        {/* Right: 3-Destination Middleware Diagram */}
        <div className="bg-[#070A16]/90 border border-slate-800 rounded-xl p-4 sm:p-5 flex flex-col gap-3 min-w-[300px] sm:min-w-[410px] shadow-inner">
          <div className="flex items-center justify-between text-[10px] font-bold uppercase tracking-wider text-slate-400 pb-2 border-b border-slate-800">
            <span>Destination-Aware Pipeline</span>
            <span className="text-sky-400 font-mono">PL1–PL4 Policy Engine</span>
          </div>

          <div className="flex items-center justify-between gap-2 pt-1">
            {/* Input */}
            <div className="flex flex-col items-center text-center p-2 rounded-lg bg-slate-900/90 border border-slate-800 w-20">
              <FileJson className="w-4 h-4 text-slate-300 mb-1" />
              <span className="text-[10px] font-bold text-slate-200">JSON</span>
              <span className="text-[8px] text-slate-400">Dummy Input</span>
            </div>

            <ArrowRight className="w-4 h-4 text-sky-400 shrink-0" />

            {/* Middleware */}
            <div className="flex flex-col items-center text-center p-2.5 rounded-lg bg-gradient-to-b from-sky-950/80 to-blue-950/80 border border-sky-500/40 w-32 relative">
              <span className="absolute -top-2 -right-1 bg-sky-500 text-[8px] font-black text-slate-950 px-1.5 rounded-full">
                MIDDLEWARE
              </span>
              <Lock className="w-4 h-4 text-sky-300 mb-1" />
              <span className="text-[10px] font-extrabold text-sky-200">MemShield-UPI</span>
              <span className="text-[8px] text-sky-400 font-mono">Detect • Decide • Protect</span>
            </div>

            <ArrowRight className="w-4 h-4 text-sky-400 shrink-0" />

            {/* 3 Destinations */}
            <div className="flex flex-col gap-1.5 w-28">
              <div className="flex items-center gap-1.5 px-2 py-1 rounded bg-slate-900 border border-slate-800 text-[10px] font-bold text-emerald-300">
                <Landmark className="w-3 h-3" /> Bank Sim
              </div>
              <div className="flex items-center gap-1.5 px-2 py-1 rounded bg-slate-900 border border-slate-800 text-[10px] font-bold text-indigo-300">
                <Brain className="w-3 h-3" /> AI Sim
              </div>
              <div className="flex items-center gap-1.5 px-2 py-1 rounded bg-slate-900 border border-slate-800 text-[10px] font-bold text-amber-300">
                <BarChart3 className="w-3 h-3" /> Analytics
              </div>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
};
