import React from 'react';
import { Settings as SettingsIcon, Database, Palette, Server, Shield } from 'lucide-react';
import type { HealthStatus, ThemeMode } from '../../types';
import { api } from '../../services/api';

interface SettingsTabProps {
  health: HealthStatus | null;
  currentTheme: ThemeMode;
  onSelectTheme: (theme: ThemeMode) => void;
}

export const SettingsTab: React.FC<SettingsTabProps> = ({
  health,
  currentTheme,
  onSelectTheme,
}) => {
  return (
    <div className="space-y-6 max-w-4xl animate-fadeIn">

      <div className="bg-[#0B0F22]/90 border border-slate-800 rounded-2xl p-6 sm:p-8 shadow-xl space-y-6">
        <div>
          <h3 className="text-base font-extrabold uppercase tracking-wider text-white flex items-center gap-2">
            <SettingsIcon className="w-5 h-5 text-sky-400" />
            <span>MemShield-UPI Settings & Integration Status</span>
          </h3>
          <p className="text-xs text-slate-400 mt-1">
            Read-only system status and UI theme configuration. Backend persistence is cleanly separated for Dev 1 MongoDB integration.
          </p>
        </div>

        <div className="divide-y divide-slate-800 space-y-2">

          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 py-4">
            <div>
              <h4 className="text-xs font-bold uppercase text-white flex items-center gap-2">
                <Server className="w-4 h-4 text-sky-400" />
                <span>FastAPI Backend Endpoint</span>
              </h4>
              <p className="text-xs text-slate-400 mt-1 font-mono">{api.getBaseUrl()}</p>
            </div>
            <span className={`px-3 py-1 rounded-full border text-[11px] font-mono font-bold ${
              health?.connected
                ? "bg-emerald-500/15 text-emerald-300 border-emerald-500/30"
                : "bg-amber-500/15 text-amber-300 border-amber-500/30"
            }`}>
              {health?.connected ? "ONLINE" : "OFFLINE"}
            </span>
          </div>

          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 py-4">
            <div>
              <h4 className="text-xs font-bold uppercase text-white flex items-center gap-2">
                <Database className="w-4 h-4 text-purple-400" />
                <span>Persistence Layer (Dev 1 Handover)</span>
              </h4>
              <p className="text-xs text-slate-400 mt-1">
                Currently using temporary in-memory repositories for demo runs. MongoDB will be plugged in by Dev 1 via repository interfaces.
              </p>
            </div>
            <span className="px-3 py-1 rounded-full bg-slate-900 border border-slate-700 text-[11px] font-mono text-sky-300 font-bold shrink-0">
              {health?.mongodb_status === "connected" ? "MongoDB" : "IN_MEMORY_TEMP"}
            </span>
          </div>

          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 py-4">
            <div>
              <h4 className="text-xs font-bold uppercase text-white flex items-center gap-2">
                <Shield className="w-4 h-4 text-emerald-400" />
                <span>Academic Scope Disclaimer</span>
              </h4>
              <p className="text-xs text-slate-400 mt-1 max-w-lg">
                MemShield-UPI is a B.Tech CSE mini-project proof-of-concept using dummy data only. It does not connect to real banks, NPCI, or actual UPI payment networks.
              </p>
            </div>
          </div>

          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 py-4">
            <div>
              <h4 className="text-xs font-bold uppercase text-white flex items-center gap-2">
                <Palette className="w-4 h-4 text-sky-400" />
                <span>Console Visual Theme</span>
              </h4>
              <p className="text-xs text-slate-400 mt-1">Choose your preferred dashboard theme.</p>
            </div>

            <select
              value={currentTheme}
              onChange={e => onSelectTheme(e.target.value as ThemeMode)}
              className="bg-[#070A18] border border-slate-700 px-4 py-2 rounded-xl text-xs text-white focus:outline-none focus:border-sky-500 font-bold cursor-pointer"
            >
              <option value="cyber">Midnight Cyber (Default)</option>
              <option value="indigo">Deep Space Indigo</option>
              <option value="emerald">Matrix Zero-Trust</option>
              <option value="light">Enterprise Daylight</option>
            </select>
          </div>

        </div>
      </div>

    </div>
  );
};
