import React from 'react';
import {
  Shield,
  Activity,
  PlayCircle,
  Layers,
  ListChecks,
  Server,
  FileText,
  Settings as SettingsIcon,
} from 'lucide-react';
import type { HealthStatus } from '../types';

interface NavItem {
  id: string;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
  badge?: string;
}

interface NavSection {
  group: string;
  items: NavItem[];
}

interface SidebarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  health: HealthStatus | null;
}

export const Sidebar: React.FC<SidebarProps> = ({
  activeTab,
  setActiveTab,
  health,
}) => {
  const navSections: NavSection[] = [
    {
      group: "Middleware Workflow",
      items: [
        { id: "overview", label: "Overview Dashboard", icon: Activity },
        { id: "playground", label: "Protection Playground", icon: PlayCircle, badge: "Live" },
        { id: "classification", label: "Privacy Classification", icon: Layers },
      ]
    },
    {
      group: "Policies & Routing",
      items: [
        { id: "policies", label: "Destination Policies", icon: ListChecks },
        { id: "destinations", label: "Destination Simulators", icon: Server, badge: "3" },
        { id: "audit", label: "Audit Logs", icon: FileText },
      ]
    },
    {
      group: "System",
      items: [
        { id: "settings", label: "Settings", icon: SettingsIcon },
      ]
    }
  ];

  return (
    <aside className="w-64 bg-[#070A18] border-r border-slate-800/80 flex flex-col justify-between shrink-0 relative z-30 select-none">

      {/* Brand Header */}
      <div>
        <div className="flex items-center gap-3 px-6 py-5 border-b border-slate-800/80 bg-[#060814]">
          <div className="w-10 h-10 bg-gradient-to-tr from-sky-500 via-blue-600 to-indigo-600 flex items-center justify-center rounded-xl shadow-[0_0_20px_rgba(14,165,233,0.35)]">
            <Shield className="w-5.5 h-5.5 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-1.5">
              <h2 className="font-extrabold text-base tracking-tight text-white">MemShield</h2>
              <span className="text-[9px] font-mono bg-sky-500/20 text-sky-400 border border-sky-500/30 px-1 py-0.2 rounded font-bold">UPI</span>
            </div>
            <span className="text-[10px] text-slate-400 tracking-wide font-medium">Destination-Aware Middleware</span>
          </div>
        </div>

        {/* Navigation Items */}
        <nav className="p-3.5 space-y-5 overflow-y-auto max-h-[calc(100vh-190px)]">
          {navSections.map((sec, secIdx) => (
            <div key={secIdx} className="space-y-1">
              <div className="px-3 text-[10px] font-extrabold uppercase tracking-widest text-slate-400 mb-1.5">
                {sec.group}
              </div>

              {sec.items.map(item => {
                const Icon = item.icon;
                const isActive = activeTab === item.id;

                return (
                  <button
                    key={item.id}
                    onClick={() => setActiveTab(item.id)}
                    className={`w-full flex items-center justify-between px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all duration-200 cursor-pointer ${
                      isActive
                        ? "bg-gradient-to-r from-sky-500/20 via-blue-600/20 to-indigo-600/20 text-sky-300 border border-sky-500/30 shadow-[0_2px_12px_rgba(14,165,233,0.15)]"
                        : "text-slate-400 hover:bg-[#0E132A] hover:text-white border border-transparent"
                    }`}
                  >
                    <div className="flex items-center gap-3">
                      <Icon className={`w-4 h-4 transition-colors ${isActive ? "text-sky-400" : "text-slate-500"}`} />
                      <span>{item.label}</span>
                    </div>

                    {item.badge && (
                      <span className="px-1.5 py-0.5 text-[9px] font-bold rounded-md bg-sky-500/20 text-sky-300 border border-sky-500/30 uppercase">
                        {item.badge}
                      </span>
                    )}
                  </button>
                );
              })}
            </div>
          ))}
        </nav>
      </div>

      {/* Footer Persistence Status */}
      <div className="p-3.5 border-t border-slate-800/80 bg-[#060814]">
        <div className="p-3 rounded-xl bg-[#0C1024] border border-slate-800/60 space-y-1">
          <div className="flex items-center justify-between">
            <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Backend</span>
            <span className={`text-[10px] font-mono font-bold ${health?.connected ? "text-emerald-400" : "text-amber-400"}`}>
              {health?.connected ? "ONLINE" : "OFFLINE"}
            </span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Storage</span>
            <span className="text-[10px] font-mono text-sky-400">
              {health?.mongodb_status === "connected" ? "MongoDB" : "Temp In-Mem"}
            </span>
          </div>
          <p className="text-[9px] text-slate-500 pt-1">Academic PoC • Dummy data only</p>
        </div>
      </div>

    </aside>
  );
};
