import React from 'react';
import { Landmark, Brain, BarChart3, RefreshCw, AlertTriangle } from 'lucide-react';
import type { DestinationsPayload } from '../../types';
import { DEMO_DESTINATIONS } from '../../data/mockData';

interface DestinationsTabProps {
  data: DestinationsPayload | null;
  onRefresh: () => void;
}

export const DestinationsTab: React.FC<DestinationsTabProps> = ({ data, onRefresh }) => {
  const destinations = data?.destinations && data.destinations.length > 0 ? data.destinations : DEMO_DESTINATIONS;
  const isDemo = !data || data.source === "DEMO_FALLBACK";

  const getVisuals = (id: string) => {
    if (id === "BANK") return { icon: <Landmark className="w-5 h-5 text-emerald-400" />, border: "border-emerald-500/30", text: "text-emerald-300" };
    if (id === "AI") return { icon: <Brain className="w-5 h-5 text-indigo-400" />, border: "border-indigo-500/30", text: "text-indigo-300" };
    return { icon: <BarChart3 className="w-5 h-5 text-amber-400" />, border: "border-amber-500/30", text: "text-amber-300" };
  };

  return (
    <div className="space-y-6 animate-fadeIn">

      <div className="bg-[#0B0F22]/90 border border-slate-800 rounded-2xl p-6 shadow-xl flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h3 className="text-sm font-extrabold uppercase tracking-wider text-white">
            Local Academic Destination Simulators
          </h3>
          <p className="text-xs text-slate-400 mt-1">
            Each simulator displays ONLY the permitted protected payload it actually received. Blocked fields (OTP/PIN/Password) are never delivered.
          </p>
        </div>
        <button
          onClick={onRefresh}
          className="px-4 py-2 bg-slate-800 hover:bg-slate-700 border border-slate-700 rounded-xl text-xs font-bold text-white flex items-center gap-2 shrink-0 cursor-pointer"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span>Refresh Receipts</span>
        </button>
      </div>

      {isDemo && (
        <div className="flex items-start gap-2.5 bg-amber-500/10 border border-amber-500/30 rounded-xl px-4 py-3 text-xs text-amber-200">
          <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5 text-amber-400" />
          <span>{data?.note || "Backend offline — connect FastAPI backend to inspect live simulator receipts."}</span>
        </div>
      )}

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        {destinations.map(dest => {
          const vis = getVisuals(dest.id);
          const deliveries = data?.deliveries?.[dest.id] || [];

          return (
            <div key={dest.id} className={`bg-[#0B0F22]/90 border ${vis.border} rounded-2xl p-6 shadow-xl flex flex-col gap-4`}>
              <div className="flex items-start justify-between gap-2 pb-4 border-b border-slate-800">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-slate-900 border border-slate-800 flex items-center justify-center shrink-0">
                    {vis.icon}
                  </div>
                  <div>
                    <h4 className={`text-sm font-black ${vis.text}`}>{dest.name}</h4>
                    <span className="text-[10px] font-mono text-slate-400">{dest.mode}</span>
                  </div>
                </div>
                <span className="px-2 py-0.5 rounded bg-slate-900 border border-slate-800 text-[10px] font-mono text-slate-300 font-bold">
                  {deliveries.length} Received
                </span>
              </div>

              <p className="text-xs text-slate-300 leading-relaxed">{dest.description}</p>

              <div className="space-y-3 flex-1">
                {deliveries.length === 0 ? (
                  <div className="bg-[#070A18] border border-slate-800 rounded-xl p-5 text-center text-xs text-slate-500">
                    No payloads received yet. Send a request to <strong className="text-slate-300">{dest.id}</strong> from Protection Playground.
                  </div>
                ) : (
                  deliveries.slice(0, 5).map(del => (
                    <div key={`${del.request_id}-${del.timestamp}`} className="bg-[#070A18] border border-slate-800 rounded-xl p-4 space-y-2">
                      <div className="flex items-center justify-between text-[10px] font-mono">
                        <span className="text-sky-400 font-bold">{del.request_id}</span>
                        <span className="text-emerald-400 font-bold">{del.status}</span>
                      </div>
                      <p className="text-[10px] text-slate-400 font-mono">
                        Received: {del.fields_received.length} field(s) • Blocked: {del.blocked_fields.length}
                      </p>
                      <pre className="text-[11px] font-mono text-slate-200 overflow-x-auto max-h-40 bg-[#050712] p-2.5 rounded-lg border border-slate-900">
                        {JSON.stringify(del.payload, null, 2)}
                      </pre>
                    </div>
                  ))
                )}
              </div>
            </div>
          );
        })}
      </div>

    </div>
  );
};
