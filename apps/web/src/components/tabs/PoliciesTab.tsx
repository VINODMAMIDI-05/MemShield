import React from 'react';
import { ListChecks, AlertTriangle } from 'lucide-react';
import type { PolicyAction, PolicyMatrixResponse, PrivacyLevel } from '../../types';
import { ACADEMIC_DISCLAIMER, DEMO_POLICY_MATRIX } from '../../data/mockData';

interface PoliciesTabProps {
  policyData: PolicyMatrixResponse | null;
}

const actionClass = (action: PolicyAction) => {
  switch (action) {
    case "BLOCK": return "bg-rose-500/15 text-rose-300 border-rose-500/30";
    case "ALLOW": return "bg-emerald-500/15 text-emerald-300 border-emerald-500/30";
    case "TOKENIZE": return "bg-purple-500/15 text-purple-300 border-purple-500/30";
    case "ANONYMIZE": return "bg-indigo-500/15 text-indigo-300 border-indigo-500/30";
    case "PSEUDONYMIZE": return "bg-teal-500/15 text-teal-300 border-teal-500/30";
    default: return "bg-amber-500/15 text-amber-300 border-amber-500/30";
  }
};

const levelClass = (level: PrivacyLevel) => {
  switch (level) {
    case "PL4": return "bg-rose-500/15 text-rose-300 border-rose-500/30";
    case "PL3": return "bg-amber-500/15 text-amber-300 border-amber-500/30";
    case "PL2": return "bg-sky-500/15 text-sky-300 border-sky-500/30";
    default: return "bg-slate-700/40 text-slate-300 border-slate-600/40";
  }
};

export const PoliciesTab: React.FC<PoliciesTabProps> = ({ policyData }) => {
  const rows = policyData?.matrix && policyData.matrix.length > 0 ? policyData.matrix : DEMO_POLICY_MATRIX;
  const isFallback = !policyData || policyData.source === "DEMO_FALLBACK";

  return (
    <div className="space-y-6 animate-fadeIn">

      <div className="flex items-start gap-2.5 bg-sky-500/10 border border-sky-500/30 rounded-xl px-4 py-3 text-xs text-sky-200">
        <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5 text-sky-400" />
        <span>
          <strong>Academic Demonstration Rules:</strong> {policyData?.disclaimer || ACADEMIC_DISCLAIMER}
          {isFallback ? " (Backend offline — displaying local copy of matrix.)" : " (Loaded live from FastAPI backend.)"}
        </span>
      </div>

      <div className="bg-[#0B0F22]/90 backdrop-blur-md border border-slate-800 rounded-2xl overflow-hidden shadow-xl">
        <div className="p-6 border-b border-slate-800 bg-[#070A18] flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h3 className="text-sm font-extrabold uppercase tracking-wider text-white flex items-center gap-2">
              <ListChecks className="w-4 h-4 text-sky-400" />
              <span>Destination-Aware Policy Matrix</span>
            </h3>
            <p className="text-xs text-slate-400 mt-0.5">
              The FastAPI backend is the source of truth for policy enforcement across Bank, AI, and Analytics.
            </p>
          </div>
          <span className="text-[11px] font-mono text-slate-300 bg-slate-900 border border-slate-800 px-3 py-1 rounded-lg">
            {rows.length} Rules Active
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="bg-[#070A18] border-b border-slate-800 text-slate-400 uppercase tracking-wider font-extrabold text-[10px]">
                <th className="px-6 py-4">Data Type</th>
                <th className="px-6 py-4">Privacy Level</th>
                <th className="px-6 py-4 text-center">Bank</th>
                <th className="px-6 py-4 text-center">AI</th>
                <th className="px-6 py-4 text-center">Analytics</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {rows.map(row => (
                <tr key={row.data_type} className="hover:bg-[#0E132A] transition-colors">
                  <td className="px-6 py-4 font-mono font-bold text-white">
                    {row.data_type.replace(/_/g, " ")}
                  </td>
                  <td className="px-6 py-4">
                    <span className={`px-2.5 py-0.5 rounded-full border font-mono font-bold text-[10px] ${levelClass(row.privacy_level)}`}>
                      {row.privacy_level}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-center">
                    <span className={`px-2.5 py-1 rounded-md border font-black text-[10px] uppercase ${actionClass(row.bank)}`}>
                      {row.bank}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-center">
                    <span className={`px-2.5 py-1 rounded-md border font-black text-[10px] uppercase ${actionClass(row.ai)}`}>
                      {row.ai}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-center">
                    <span className={`px-2.5 py-1 rounded-md border font-black text-[10px] uppercase ${actionClass(row.analytics)}`}>
                      {row.analytics}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Tokenization Honesty Note */}
      <div className="bg-[#0B0F22]/90 border border-slate-800 rounded-2xl p-5 text-xs text-slate-300 space-y-1">
        <p><strong className="text-white">Protection Operations:</strong> ALLOW, MASK, TOKENIZE, ANONYMIZE, PSEUDONYMIZE, BLOCK.</p>
        <p className="text-slate-400">
          Note: <code className="font-mono text-purple-300">TOKENIZE</code> generates opaque non-reversible demo tokens (<code className="font-mono">TOK_ACC_...</code>).
          Reversible tokenization requires a secure encrypted token vault (planned for MongoDB integration by Dev 1).
        </p>
      </div>

    </div>
  );
};
