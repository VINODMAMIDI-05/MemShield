import React from 'react';
import { Layers, Shield, UserCheck, CreditCard, Lock } from 'lucide-react';
import type { PrivacyLevelInfo } from '../../types';
import { DEMO_PRIVACY_LEVELS } from '../../data/mockData';

interface ClassificationTabProps {
  levels: PrivacyLevelInfo[];
}

export const ClassificationTab: React.FC<ClassificationTabProps> = ({ levels }) => {
  const items = levels.length > 0 ? levels : DEMO_PRIVACY_LEVELS;

  const getStyle = (level: string) => {
    switch (level) {
      case "PL4":
        return {
          icon: <Lock className="w-5 h-5 text-rose-400" />,
          badge: "bg-rose-500/15 text-rose-300 border-rose-500/30",
          border: "border-rose-500/30",
        };
      case "PL3":
        return {
          icon: <CreditCard className="w-5 h-5 text-amber-400" />,
          badge: "bg-amber-500/15 text-amber-300 border-amber-500/30",
          border: "border-amber-500/30",
        };
      case "PL2":
        return {
          icon: <UserCheck className="w-5 h-5 text-sky-400" />,
          badge: "bg-sky-500/15 text-sky-300 border-sky-500/30",
          border: "border-sky-500/30",
        };
      default:
        return {
          icon: <Shield className="w-5 h-5 text-emerald-400" />,
          badge: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
          border: "border-emerald-500/30",
        };
    }
  };

  return (
    <div className="space-y-6 animate-fadeIn">
      <div className="bg-[#0B0F22]/90 border border-slate-800 rounded-2xl p-6 shadow-xl">
        <h3 className="text-sm font-extrabold uppercase tracking-wider text-white flex items-center gap-2">
          <Layers className="w-4 h-4 text-sky-400" />
          <span>Privacy Classification Levels (PL1–PL4)</span>
        </h3>
        <p className="text-xs text-slate-400 mt-1">
          Every detected JSON field is assigned one of four academic privacy classification levels before destination policy evaluation.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {items.map(item => {
          const st = getStyle(item.level);
          return (
            <div key={item.level} className={`bg-[#0B0F22]/90 border ${st.border} rounded-2xl p-6 shadow-xl space-y-4`}>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-slate-900 border border-slate-800 flex items-center justify-center">
                    {st.icon}
                  </div>
                  <div>
                    <h4 className="text-sm font-black text-white">{item.name}</h4>
                    <span className="text-[11px] font-mono text-slate-400">Classification Tier</span>
                  </div>
                </div>
                <span className={`px-3 py-1 rounded-full border font-mono font-black text-xs ${st.badge}`}>
                  {item.level}
                </span>
              </div>

              <p className="text-xs text-slate-300 leading-relaxed">{item.description}</p>

              <div className="pt-3 border-t border-slate-800">
                <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Example Data Types</span>
                <div className="flex flex-wrap gap-2 mt-2">
                  {item.examples.map(ex => (
                    <span key={ex} className="px-2.5 py-1 rounded-lg bg-[#070A18] border border-slate-800 text-[11px] font-mono text-slate-200">
                      {ex}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
