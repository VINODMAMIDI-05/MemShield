import React from 'react';
import { RefreshCw, Play, Database } from 'lucide-react';
import type { HealthStatus, ThemeMode } from '../types';
import { ThemeSelector } from './ThemeSelector';

interface HeaderProps {
  activeTab: string;
  onRefresh: () => void;
  onLaunchSimulator: () => void;
  health: HealthStatus | null;
  currentTheme: ThemeMode;
  onSelectTheme: (theme: ThemeMode) => void;
}

export const Header: React.FC<HeaderProps> = ({
  activeTab,
  onRefresh,
  onLaunchSimulator,
  health,
  currentTheme,
  onSelectTheme,
}) => {
  const getTabLabel = (id: string) => {
    switch (id) {
      case "overview": return "Overview Dashboard";
      case "playground": return "Protection Playground";
      case "classification": return "Privacy Classification (PL1–PL4)";
      case "policies": return "Destination Policies Matrix";
      case "destinations": return "Destination Simulators (Bank / AI / Analytics)";
      case "audit": return "Audit Logs";
      case "settings": return "Settings & Persistence Status";
      default: return id;
    }
  };

  return (
    <header className="h-16 border-b border-slate-800 bg-[#070A18] flex items-center justify-between px-6 sm:px-8 shrink-0 relative z-30 shadow-md">

      {/* Tab Title & Status */}
      <div className="flex items-center gap-4 min-w-0">
        <h1 className="text-sm sm:text-base font-black uppercase tracking-wider text-white truncate">
          {getTabLabel(activeTab)}
        </h1>

        <div className="hidden md:flex items-center gap-2 px-3 py-1 bg-slate-900/90 border border-slate-800 rounded-full text-[11px] font-bold shrink-0">
          <span className={`w-2 h-2 rounded-full ${
            health?.connected
              ? "bg-emerald-500 animate-pulse shadow-[0_0_10px_rgba(16,185,129,0.7)]"
              : "bg-amber-500 shadow-[0_0_10px_rgba(245,158,11,0.7)]"
          }`}></span>
          <span className="text-slate-400">API:</span>
          <span className={`font-mono uppercase font-black ${health?.connected ? "text-emerald-400" : "text-amber-400"}`}>
            {health?.connected ? "CONNECTED" : "DEMO FALLBACK"}
          </span>
        </div>

        <div className="hidden lg:flex items-center gap-1.5 px-2.5 py-1 bg-sky-950/40 border border-sky-500/30 text-sky-300 rounded-full text-[10px] font-semibold shrink-0">
          <Database className="w-3.5 h-3.5 text-sky-400" />
          <span>{health?.mongodb_status === "connected" ? "MongoDB Connected" : "Temp In-Memory (Dev 1 DB Pending)"}</span>
        </div>
      </div>

      {/* Action buttons */}
      <div className="flex items-center gap-3 shrink-0">
        <ThemeSelector currentTheme={currentTheme} onSelectTheme={onSelectTheme} />

        {activeTab !== "playground" && (
          <button
            onClick={onLaunchSimulator}
            className="flex items-center gap-1.5 px-3.5 py-1.5 bg-gradient-to-r from-sky-500 to-blue-600 hover:from-sky-400 hover:to-blue-500 text-white rounded-lg text-xs font-bold transition-all shadow-[0_2px_10px_rgba(14,165,233,0.3)] cursor-pointer"
          >
            <Play className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Playground</span>
          </button>
        )}

        <button
          onClick={onRefresh}
          className="p-2 bg-[#0F1426] hover:bg-[#161D36] border border-slate-800 rounded-lg text-slate-400 hover:text-white transition-all shadow-sm cursor-pointer"
          title="Refresh Data"
        >
          <RefreshCw className="w-4 h-4" />
        </button>
      </div>

    </header>
  );
};
