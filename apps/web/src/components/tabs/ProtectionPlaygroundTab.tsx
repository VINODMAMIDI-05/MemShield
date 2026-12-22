import React, { useState } from 'react';
import {
  Play,
  RotateCcw,
  Landmark,
  Brain,
  BarChart3,
  AlertTriangle,
  ShieldCheck,
  Lock,
  CheckCircle2,
  RefreshCw,
} from 'lucide-react';
import type { Destination, MiddlewareProcessResponse, PolicyAction, PrivacyLevel } from '../../types';
import { SAMPLE_UPI_PAYLOAD } from '../../data/mockData';
import { api } from '../../services/api';

interface ProtectionPlaygroundTabProps {
  connected: boolean;
  onProcessed: () => void;
}

const DESTINATION_OPTIONS: { id: Destination; label: string; desc: string; icon: React.ComponentType<{ className?: string }> }[] = [
  { id: "BANK", label: "Bank", desc: "Tokenize account, mask contacts, allow amount", icon: Landmark },
  { id: "AI", label: "AI", desc: "Mask contacts & account, allow amount", icon: Brain },
  { id: "ANALYTICS", label: "Analytics", desc: "Anonymize PII & financial fields", icon: BarChart3 },
];

const levelBadge = (level: PrivacyLevel) => {
  switch (level) {
    case "PL4": return "bg-rose-500/15 text-rose-300 border-rose-500/30";
    case "PL3": return "bg-amber-500/15 text-amber-300 border-amber-500/30";
    case "PL2": return "bg-sky-500/15 text-sky-300 border-sky-500/30";
    default: return "bg-slate-700/40 text-slate-300 border-slate-600/40";
  }
};

const actionBadge = (action?: PolicyAction) => {
  switch (action) {
    case "BLOCK": return "bg-rose-500/15 text-rose-300 border-rose-500/30";
    case "ALLOW": return "bg-emerald-500/15 text-emerald-300 border-emerald-500/30";
    case "TOKENIZE": return "bg-purple-500/15 text-purple-300 border-purple-500/30";
    case "ANONYMIZE": return "bg-indigo-500/15 text-indigo-300 border-indigo-500/30";
    case "PSEUDONYMIZE": return "bg-teal-500/15 text-teal-300 border-teal-500/30";
    default: return "bg-amber-500/15 text-amber-300 border-amber-500/30";
  }
};

export const ProtectionPlaygroundTab: React.FC<ProtectionPlaygroundTabProps> = ({
  connected,
  onProcessed,
}) => {
  const [jsonInput, setJsonInput] = useState<string>(JSON.stringify(SAMPLE_UPI_PAYLOAD, null, 2));
  const [destination, setDestination] = useState<Destination>("BANK");
  const [statusText, setStatusText] = useState<string>("Ready");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<MiddlewareProcessResponse | null>(null);

  const handleProtect = async () => {
    setError(null);
    setResult(null);

    let parsed: unknown;
    try {
      parsed = JSON.parse(jsonInput);
      if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
        setError("Input must be a valid JSON object (e.g. { \"user\": { ... } }).");
        return;
      }
    } catch {
      setError("Invalid JSON syntax. Please check commas, quotes, and brackets.");
      return;
    }

    setLoading(true);
    setStatusText(`Processing for ${destination}...`);
    try {
      const response = await api.protectData(parsed as Record<string, unknown>, destination);
      setResult(response);
      setStatusText(`Completed (${response.request_id})`);
      onProcessed();
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : "Failed to reach FastAPI backend.";
      setError(message);
      setStatusText("Failed");
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setJsonInput(JSON.stringify(SAMPLE_UPI_PAYLOAD, null, 2));
    setDestination("BANK");
    setResult(null);
    setError(null);
    setStatusText("Ready");
  };

  return (
    <div className="space-y-6 animate-fadeIn">

      {!connected && (
        <div className="flex items-start gap-2.5 bg-rose-500/10 border border-rose-500/30 rounded-xl px-4 py-3 text-xs text-rose-200">
          <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5 text-rose-400" />
          <span>
            <strong>Backend Not Connected:</strong> The playground sends real requests to{" "}
            <code className="font-mono">{api.getBaseUrl()}/api/v1/protection/sanitize</code> and will not display fake mock protection results.
            Start the FastAPI backend to test live processing.
          </span>
        </div>
      )}

      {/* Input & Controls */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-[#0B0F22]/90 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-sm font-extrabold uppercase tracking-wider text-white">
                Dummy JSON Input Editor
              </h3>
              <p className="text-xs text-slate-400 mt-0.5">
                Original input stays strictly in this local editor and is never logged raw. Use dummy data only.
              </p>
            </div>
            <span className="text-[11px] font-mono text-sky-400 bg-slate-900 border border-slate-800 px-2.5 py-1 rounded-lg">
              Status: {statusText}
            </span>
          </div>

          <textarea
            rows={12}
            value={jsonInput}
            onChange={e => setJsonInput(e.target.value)}
            spellCheck={false}
            className="w-full bg-[#070A18] border border-slate-800 focus:border-sky-500 rounded-xl p-4 text-xs font-mono text-slate-100 leading-relaxed focus:outline-none"
          />

          {error && (
            <div className="flex items-start gap-2 bg-rose-500/10 border border-rose-500/30 rounded-xl px-4 py-3 text-xs text-rose-200">
              <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5 text-rose-400" />
              <span>{error}</span>
            </div>
          )}

          <div className="flex flex-wrap items-center gap-3 pt-2">
            <button
              onClick={handleProtect}
              disabled={loading}
              className="px-6 py-2.5 bg-gradient-to-r from-sky-500 to-blue-600 hover:from-sky-400 hover:to-blue-500 text-white rounded-xl text-xs font-bold flex items-center gap-2 disabled:opacity-50 cursor-pointer"
            >
              {loading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
              <span>{loading ? "Protecting..." : "Protect Data"}</span>
            </button>

            <button
              onClick={handleReset}
              disabled={loading}
              className="px-4 py-2.5 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded-xl text-xs font-bold flex items-center gap-2 cursor-pointer"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              <span>Reset</span>
            </button>
          </div>
        </div>

        {/* Destination Selector */}
        <div className="bg-[#0B0F22]/90 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
          <div>
            <h3 className="text-sm font-extrabold uppercase tracking-wider text-white">
              Select Destination
            </h3>
            <p className="text-xs text-slate-400 mt-0.5">
              Policy decisions are enforced on the FastAPI backend based on the chosen destination.
            </p>
          </div>

          <div className="space-y-3">
            {DESTINATION_OPTIONS.map(opt => {
              const Icon = opt.icon;
              const selected = destination === opt.id;
              return (
                <button
                  key={opt.id}
                  onClick={() => setDestination(opt.id)}
                  className={`w-full text-left p-4 rounded-xl border transition-all cursor-pointer ${
                    selected
                      ? "bg-sky-500/15 border-sky-500 text-white shadow-[0_0_15px_rgba(14,165,233,0.18)]"
                      : "bg-[#070A18] border-slate-800 text-slate-300 hover:border-slate-700"
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2 font-bold text-xs">
                      <Icon className={`w-4 h-4 ${selected ? "text-sky-400" : "text-slate-400"}`} />
                      <span>{opt.label}</span>
                    </div>
                    {selected && <CheckCircle2 className="w-4 h-4 text-sky-400" />}
                  </div>
                  <p className="text-[11px] text-slate-400 mt-1">{opt.desc}</p>
                </button>
              );
            })}
          </div>
        </div>
      </div>

      {/* Results Display */}
      {result && (
        <div className="space-y-6">

          {/* Workflow Steps Summary */}
          <div className="bg-[#0B0F22]/90 border border-slate-800 rounded-2xl p-6 shadow-xl">
            <div className="flex flex-wrap items-center justify-between gap-2 pb-4 border-b border-slate-800 mb-4">
              <h3 className="text-sm font-extrabold uppercase tracking-wider text-white flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-emerald-400" />
                <span>Pipeline Execution ({result.request_id})</span>
              </h3>
              <span className="text-[11px] font-mono px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-800 text-sky-300">
                Audit: {result.audit_status} • {result.persistence_mode}
              </span>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2.5">
              {result.workflow.map(step => (
                <div key={step.stage} className="p-3 bg-[#070A18] border border-slate-800 rounded-xl">
                  <div className="text-[10px] font-black uppercase text-sky-400">{step.stage}</div>
                  <div className="text-[10px] font-mono text-emerald-400 mt-0.5 truncate">{step.status}</div>
                  <p className="text-[10px] text-slate-400 mt-1 leading-snug">{step.summary}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Detected Fields Table (NO raw PL4 values) */}
          <div className="bg-[#0B0F22]/90 border border-slate-800 rounded-2xl overflow-hidden shadow-xl">
            <div className="p-5 bg-[#070A18] border-b border-slate-800 flex items-center justify-between">
              <h3 className="text-sm font-extrabold uppercase tracking-wider text-white">
                Detected Fields, Privacy Levels & Actions
              </h3>
              <span className="text-xs font-mono text-rose-300 bg-rose-500/10 border border-rose-500/30 px-2.5 py-1 rounded-lg">
                Blocked Fields: {result.blocked_fields.length}
              </span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="bg-[#070A18] border-b border-slate-800 text-slate-400 uppercase text-[10px] font-extrabold">
                    <th className="px-5 py-3">Field Name</th>
                    <th className="px-5 py-3">Data Type</th>
                    <th className="px-5 py-3">Privacy Level</th>
                    <th className="px-5 py-3">Protection Action</th>
                    <th className="px-5 py-3">Routing Status</th>
                    <th className="px-5 py-3">Safe Output Preview</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800">
                  {result.detected_fields.map(field => (
                    <tr key={field.field_name} className="hover:bg-[#0E132A]">
                      <td className="px-5 py-3 font-mono font-bold text-white">{field.field_name}</td>
                      <td className="px-5 py-3 font-mono text-slate-300">{field.data_type}</td>
                      <td className="px-5 py-3">
                        <span className={`px-2 py-0.5 rounded border font-mono font-bold text-[10px] ${levelBadge(field.privacy_level)}`}>
                          {field.privacy_level}
                        </span>
                      </td>
                      <td className="px-5 py-3">
                        <span className={`px-2 py-0.5 rounded border font-black text-[10px] ${actionBadge(field.action)}`}>
                          {field.action}
                        </span>
                      </td>
                      <td className="px-5 py-3 font-mono text-[11px] text-slate-300">{field.routing_status}</td>
                      <td className="px-5 py-3 font-mono text-[11px] text-sky-300">{field.preview}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Protected Output vs Destination Simulator Response */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-[#0B0F22]/90 border border-slate-800 rounded-2xl p-5 shadow-xl space-y-3">
              <div className="flex items-center justify-between">
                <h4 className="text-xs font-extrabold uppercase tracking-wider text-white">
                  Protected Output (Middleware View)
                </h4>
                <span className="text-[10px] font-mono text-slate-400">Blocked fields marked, never sent</span>
              </div>
              <pre className="bg-[#070A18] border border-slate-800 rounded-xl p-4 text-xs font-mono text-sky-200 overflow-x-auto max-h-72">
                {JSON.stringify(result.protected_output, null, 2)}
              </pre>
            </div>

            <div className="bg-[#0B0F22]/90 border border-slate-800 rounded-2xl p-5 shadow-xl space-y-3">
              <div className="flex items-center justify-between">
                <h4 className="text-xs font-extrabold uppercase tracking-wider text-white">
                  {result.destination_response.destination} Simulator Response
                </h4>
                <span className="px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-300 border border-emerald-500/30 font-mono text-[10px] font-bold">
                  {result.destination_response.status}
                </span>
              </div>
              <p className="text-xs text-slate-300">{result.destination_response.confirmation}</p>
              <pre className="bg-[#070A18] border border-slate-800 rounded-xl p-4 text-xs font-mono text-emerald-200 overflow-x-auto max-h-56">
                {JSON.stringify(result.destination_response.payload, null, 2)}
              </pre>
            </div>
          </div>

          {/* Blocked Fields Callout */}
          {result.blocked_fields.length > 0 && (
            <div className="flex items-start gap-2.5 bg-rose-500/10 border border-rose-500/30 rounded-xl px-4 py-3 text-xs text-rose-200">
              <Lock className="w-4 h-4 shrink-0 mt-0.5 text-rose-400" />
              <span>
                <strong>Blocked Fields (NOT sent to {result.destination}):</strong>{" "}
                <span className="font-mono">{result.blocked_fields.join(", ")}</span>
              </span>
            </div>
          )}

        </div>
      )}

    </div>
  );
};
