import React from 'react';
import {
  Activity,
  ArrowUpRight,
  BarChart3,
  Brain,
  EyeOff,
  Landmark,
  Lock,
  Play,
  ShieldCheck,
  AlertTriangle,
} from 'lucide-react';
import type { DashboardStatsResponse } from '../../types';

interface OverviewTabProps {
  stats: DashboardStatsResponse | null;
  onNavigateTab: (tab: string) => void;
  onLaunchPlayground: () => void;
}

export const OverviewTab: React.FC<OverviewTabProps> = ({
  stats,
  onNavigateTab,
  onLaunchPlayground,
}) => {
  const isDemo = !stats || stats.source === "DEMO_FALLBACK";

  return (
    <div className="space-y-8 animate-fadeIn">

      {isDemo && (
        <div className="flex items-start gap-2.5 bg-amber-500/10 border border-amber-500/30 rounded-xl px-4 py-3 text-xs text-amber-200">
          <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5 text-amber-400" />
          <span>
            <strong>Temporary Demo Data:</strong> {stats?.note || "Backend is offline. Displaying sample counts until connected."}
          </span>
        </div>
      )}

      {/* 4 Core Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">

        <div className="bg-[#0B0F22]/90 backdrop-blur-md border border-slate-800 p-5 rounded-2xl shadow-lg">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">Requests Processed</span>
            <div className="w-8 h-8 rounded-lg bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center text-emerald-400">
              <ShieldCheck className="w-4 h-4" />
            </div>
          </div>
          <p className="text-2xl font-black text-white mt-3 tracking-tight">{stats?.total_requests ?? 0}</p>
          <p className="text-[11px] text-slate-400 mt-1.5 font-mono">
            Mode: {stats?.persistence_mode || "TEMPORARY_DEMO_DATA"}
          </p>
        </div>

        <div className="bg-[#0B0F22]/90 backdrop-blur-md border border-slate-800 p-5 rounded-2xl shadow-lg">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">Sensitive Detected</span>
            <div className="w-8 h-8 rounded-lg bg-amber-500/10 border border-amber-500/20 flex items-center justify-center text-amber-400">
              <Activity className="w-4 h-4" />
            </div>
          </div>
          <p className="text-2xl font-black text-amber-300 mt-3 tracking-tight">{stats?.total_sensitive_detected ?? 0}</p>
          <p className="text-[11px] text-slate-400 mt-1.5">PL2, PL3 & PL4 fields flagged</p>
        </div>

        <div className="bg-[#0B0F22]/90 backdrop-blur-md border border-slate-800 p-5 rounded-2xl shadow-lg">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">Protected Fields</span>
            <div className="w-8 h-8 rounded-lg bg-sky-500/10 border border-sky-500/20 flex items-center justify-center text-sky-400">
              <EyeOff className="w-4 h-4" />
            </div>
          </div>
          <p className="text-2xl font-black text-sky-300 mt-3 tracking-tight">{stats?.total_protected_fields ?? 0}</p>
          <p className="text-[11px] text-slate-400 mt-1.5">Masked, tokenized, anonymized</p>
        </div>

        <div className="bg-[#0B0F22]/90 backdrop-blur-md border border-slate-800 p-5 rounded-2xl shadow-lg">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">Blocked Fields</span>
            <div className="w-8 h-8 rounded-lg bg-rose-500/10 border border-rose-500/20 flex items-center justify-center text-rose-400">
              <Lock className="w-4 h-4" />
            </div>
          </div>
          <p className="text-2xl font-black text-rose-400 mt-3 tracking-tight">{stats?.total_blocked_fields ?? 0}</p>
          <p className="text-[11px] text-slate-400 mt-1.5">PL4 secrets never sent</p>
        </div>

      </div>

      {/* Destination Request Counts */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <button
          onClick={() => onNavigateTab("destinations")}
          className="text-left bg-[#0B0F22]/90 border border-slate-800 hover:border-emerald-500/40 p-5 rounded-2xl transition-all cursor-pointer"
        >
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-extrabold uppercase tracking-wider text-emerald-300 flex items-center gap-2">
              <Landmark className="w-4 h-4" /> Bank Requests
            </span>
            <ArrowUpRight className="w-4 h-4 text-slate-500" />
          </div>
          <p className="text-2xl font-black text-white">{stats?.bank_requests ?? 0}</p>
          <p className="text-[11px] text-slate-400 mt-1">Simulated banking destination</p>
        </button>

        <button
          onClick={() => onNavigateTab("destinations")}
          className="text-left bg-[#0B0F22]/90 border border-slate-800 hover:border-indigo-500/40 p-5 rounded-2xl transition-all cursor-pointer"
        >
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-extrabold uppercase tracking-wider text-indigo-300 flex items-center gap-2">
              <Brain className="w-4 h-4" /> AI Requests
            </span>
            <ArrowUpRight className="w-4 h-4 text-slate-500" />
          </div>
          <p className="text-2xl font-black text-white">{stats?.ai_requests ?? 0}</p>
          <p className="text-[11px] text-slate-400 mt-1">Simulated AI assistant destination</p>
        </button>

        <button
          onClick={() => onNavigateTab("destinations")}
          className="text-left bg-[#0B0F22]/90 border border-slate-800 hover:border-amber-500/40 p-5 rounded-2xl transition-all cursor-pointer"
        >
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-extrabold uppercase tracking-wider text-amber-300 flex items-center gap-2">
              <BarChart3 className="w-4 h-4" /> Analytics Requests
            </span>
            <ArrowUpRight className="w-4 h-4 text-slate-500" />
          </div>
          <p className="text-2xl font-black text-white">{stats?.analytics_requests ?? 0}</p>
          <p className="text-[11px] text-slate-400 mt-1">Simulated anonymized analytics</p>
        </button>
      </div>

      {/* Recent Activity + Quick Launch */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-[#0B0F22]/90 backdrop-blur-md border border-slate-800 rounded-2xl p-6 shadow-xl">
          <div className="flex items-center justify-between pb-4 border-b border-slate-800">
            <div>
              <h3 className="text-sm font-extrabold uppercase tracking-wider text-white flex items-center gap-2">
                <Activity className="w-4 h-4 text-sky-400" />
                <span>Recent Activity</span>
              </h3>
              <p className="text-xs text-slate-400 mt-0.5">Latest field-level protection decisions (no raw secrets shown).</p>
            </div>
            <button
              onClick={() => onNavigateTab("audit")}
              className="text-xs text-sky-400 hover:text-sky-300 font-bold flex items-center gap-1 cursor-pointer"
            >
              <span>View Audit Logs</span>
              <ArrowUpRight className="w-3.5 h-3.5" />
            </button>
          </div>

          <div className="mt-4 space-y-2.5">
            {(!stats?.recent_activity || stats.recent_activity.length === 0) ? (
              <div className="py-10 text-center text-slate-500 text-xs">
                No requests processed yet. Open the Protection Playground to run a dummy UPI payload.
              </div>
            ) : (
              stats.recent_activity.slice(0, 6).map(evt => (
                <div
                  key={evt.id}
                  className="p-3.5 bg-[#070A18] border border-slate-800 rounded-xl flex items-center justify-between text-xs"
                >
                  <div className="space-y-0.5">
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="font-mono font-bold text-white">{evt.field_name}</span>
                      <span className="px-1.5 py-0.2 rounded bg-slate-800 text-slate-300 font-mono text-[10px]">{evt.data_type}</span>
                      <span className="px-1.5 py-0.2 rounded bg-indigo-500/15 text-indigo-300 border border-indigo-500/30 font-mono text-[10px] font-bold">{evt.privacy_level}</span>
                      <span className="text-slate-500 font-mono text-[10px]">→ {evt.destination}</span>
                    </div>
                    <p className="text-[10px] text-slate-500 font-mono">
                      {evt.request_id} • {new Date(evt.timestamp).toLocaleString()}
                    </p>
                  </div>

                  <span className={`px-2.5 py-1 rounded-md font-black text-[10px] uppercase tracking-wider shrink-0 ${
                    evt.protection_action === "BLOCK"
                      ? "bg-rose-500/15 text-rose-300 border border-rose-500/30"
                      : evt.protection_action === "ALLOW"
                      ? "bg-emerald-500/15 text-emerald-300 border border-emerald-500/30"
                      : "bg-amber-500/15 text-amber-300 border border-amber-500/30"
                  }`}>
                    {evt.protection_action}
                  </span>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="bg-gradient-to-br from-[#0F1836] to-[#0A0F24] border border-sky-500/30 rounded-2xl p-6 shadow-xl flex flex-col justify-between">
          <div>
            <h4 className="text-sm font-bold text-white mb-2">Test MemShield-UPI Live</h4>
            <p className="text-xs text-slate-300 leading-relaxed">
              Submit dummy JSON containing Email, Phone, Account Number, Amount, OTP, PIN, and Password.
              Choose Bank, AI, or Analytics and inspect every workflow stage.
            </p>
          </div>
          <button
            onClick={onLaunchPlayground}
            className="mt-6 w-full py-2.5 bg-gradient-to-r from-sky-500 to-blue-600 hover:from-sky-400 hover:to-blue-500 text-white rounded-xl text-xs font-bold flex items-center justify-center gap-2 transition-all cursor-pointer"
          >
            <Play className="w-3.5 h-3.5" />
            <span>Open Protection Playground</span>
          </button>
        </div>
      </div>

    </div>
  );
};
