import React, { useState } from 'react';
import { FileText, Search, Download, AlertTriangle, RefreshCw } from 'lucide-react';
import type { AuditListResponse } from '../../types';

interface AuditLogsTabProps {
  auditData: AuditListResponse | null;
  onRefresh: () => void;
}

const escapeCSV = (value: string) => {
  const safe = /^[=+\-@\t\r]/.test(value) ? `'${value}` : value;
  return `"${safe.replace(/"/g, '""')}"`;
};

export const AuditLogsTab: React.FC<AuditLogsTabProps> = ({ auditData, onRefresh }) => {
  const [searchTerm, setSearchTerm] = useState("");
  const [destFilter, setDestFilter] = useState("ALL");
  const [levelFilter, setLevelFilter] = useState("ALL");
  const [actionFilter, setActionFilter] = useState("ALL");

  const records = auditData?.records || [];
  const isDemo = !auditData || auditData.source === "DEMO_FALLBACK";

  const filtered = records.filter(log => {
    const q = searchTerm.toLowerCase();
    const matchesSearch =
      log.request_id.toLowerCase().includes(q) ||
      log.field_name.toLowerCase().includes(q) ||
      log.data_type.toLowerCase().includes(q);
    const matchesDest = destFilter === "ALL" || log.destination === destFilter;
    const matchesLevel = levelFilter === "ALL" || log.privacy_level === levelFilter;
    const matchesAction = actionFilter === "ALL" || log.protection_action === actionFilter;
    return matchesSearch && matchesDest && matchesLevel && matchesAction;
  });

  const handleExportCSV = () => {
    const headers = [
      "Request ID",
      "Field Name",
      "Data Type",
      "Privacy Level",
      "Destination",
      "Protection Action",
      "Status",
      "Timestamp",
    ];
    const rows = filtered.map(r =>
      [
        r.request_id,
        r.field_name,
        r.data_type,
        r.privacy_level,
        r.destination,
        r.protection_action,
        r.status,
        r.timestamp,
      ].map(v => escapeCSV(String(v))).join(",")
    );
    const csv = [headers.join(","), ...rows].join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `MemShield_UPI_Audit_${Date.now()}.csv`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6 animate-fadeIn">

      <div className="flex items-start gap-2.5 bg-amber-500/10 border border-amber-500/30 rounded-xl px-4 py-3 text-xs text-amber-200">
        <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5 text-amber-400" />
        <span>
          <strong>Persistence Mode: {auditData?.persistence_mode || "TEMPORARY_DEMO_DATA"}</strong> —{" "}
          {isDemo
            ? "Showing temporary demo audit rows because the backend is offline."
            : "Records are currently stored in temporary in-memory storage (reset on restart) until Dev 1 wires MongoDB persistence."}
          {" "}Raw OTP, PIN, and password values are never logged.
        </span>
      </div>

      {/* Filters Bar */}
      <div className="bg-[#0B0F22]/90 border border-slate-800 p-5 rounded-2xl flex flex-col lg:flex-row lg:items-center justify-between gap-4 shadow-xl">
        <div className="relative flex-1 max-w-md">
          <Search className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500" />
          <input
            type="text"
            value={searchTerm}
            onChange={e => setSearchTerm(e.target.value)}
            placeholder="Search by request ID, field name, or data type..."
            className="w-full bg-[#070A18] border border-slate-800 focus:border-sky-500 pl-10 pr-4 py-2 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none"
          />
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <select
            value={destFilter}
            onChange={e => setDestFilter(e.target.value)}
            className="bg-[#070A18] border border-slate-800 px-3 py-2 rounded-xl text-xs text-white font-bold cursor-pointer"
          >
            <option value="ALL">All Destinations</option>
            <option value="BANK">BANK</option>
            <option value="AI">AI</option>
            <option value="ANALYTICS">ANALYTICS</option>
          </select>

          <select
            value={levelFilter}
            onChange={e => setLevelFilter(e.target.value)}
            className="bg-[#070A18] border border-slate-800 px-3 py-2 rounded-xl text-xs text-white font-bold cursor-pointer"
          >
            <option value="ALL">All Levels</option>
            <option value="PL1">PL1</option>
            <option value="PL2">PL2</option>
            <option value="PL3">PL3</option>
            <option value="PL4">PL4</option>
          </select>

          <select
            value={actionFilter}
            onChange={e => setActionFilter(e.target.value)}
            className="bg-[#070A18] border border-slate-800 px-3 py-2 rounded-xl text-xs text-white font-bold cursor-pointer"
          >
            <option value="ALL">All Actions</option>
            <option value="ALLOW">ALLOW</option>
            <option value="MASK">MASK</option>
            <option value="TOKENIZE">TOKENIZE</option>
            <option value="ANONYMIZE">ANONYMIZE</option>
            <option value="PSEUDONYMIZE">PSEUDONYMIZE</option>
            <option value="BLOCK">BLOCK</option>
          </select>

          <button
            onClick={onRefresh}
            className="p-2 bg-[#0F1426] border border-slate-800 rounded-xl text-slate-300 hover:text-white cursor-pointer"
            title="Refresh Audit Logs"
          >
            <RefreshCw className="w-4 h-4" />
          </button>

          <button
            onClick={handleExportCSV}
            className="px-3.5 py-2 bg-[#0F1426] hover:bg-[#161D36] border border-slate-800 rounded-xl text-xs font-bold text-slate-200 flex items-center gap-1.5 cursor-pointer"
          >
            <Download className="w-3.5 h-3.5 text-sky-400" />
            <span>Export CSV</span>
          </button>
        </div>
      </div>

      {/* Table */}
      <div className="bg-[#0B0F22]/90 border border-slate-800 rounded-2xl overflow-hidden shadow-xl">
        <div className="p-5 bg-[#070A18] border-b border-slate-800 flex items-center justify-between">
          <h3 className="text-sm font-extrabold uppercase tracking-wider text-white flex items-center gap-2">
            <FileText className="w-4 h-4 text-sky-400" />
            <span>Privacy Protection Audit Trail</span>
          </h3>
          <span className="text-xs font-mono text-slate-300 bg-slate-900 border border-slate-800 px-3 py-1 rounded-lg">
            {filtered.length} Record(s)
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="bg-[#070A18] border-b border-slate-800 text-slate-400 uppercase tracking-wider font-extrabold text-[10px]">
                <th className="px-5 py-3.5">Request ID</th>
                <th className="px-5 py-3.5">Field Name</th>
                <th className="px-5 py-3.5">Data Type</th>
                <th className="px-5 py-3.5">Privacy Level</th>
                <th className="px-5 py-3.5">Destination</th>
                <th className="px-5 py-3.5">Protection Action</th>
                <th className="px-5 py-3.5">Status</th>
                <th className="px-5 py-3.5">Timestamp</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800 text-slate-300">
              {filtered.length === 0 ? (
                <tr>
                  <td colSpan={8} className="px-5 py-10 text-center text-slate-500">
                    No matching audit records found.
                  </td>
                </tr>
              ) : (
                filtered.map(log => (
                  <tr key={log.id} className="hover:bg-[#0E132A]">
                    <td className="px-5 py-3 font-mono text-[11px] text-sky-300 font-bold">{log.request_id}</td>
                    <td className="px-5 py-3 font-mono text-[11px] text-white">{log.field_name}</td>
                    <td className="px-5 py-3 font-mono text-[11px]">{log.data_type}</td>
                    <td className="px-5 py-3 font-mono text-[11px] font-bold">{log.privacy_level}</td>
                    <td className="px-5 py-3 font-mono text-[11px]">{log.destination}</td>
                    <td className="px-5 py-3">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-black uppercase ${
                        log.protection_action === "BLOCK"
                          ? "bg-rose-500/15 text-rose-300 border border-rose-500/30"
                          : log.protection_action === "ALLOW"
                          ? "bg-emerald-500/15 text-emerald-300 border-emerald-500/30"
                          : "bg-amber-500/15 text-amber-300 border-amber-500/30"
                      }`}>
                        {log.protection_action}
                      </span>
                    </td>
                    <td className="px-5 py-3 font-mono text-[11px]">{log.status}</td>
                    <td className="px-5 py-3 font-mono text-[11px] text-slate-400">
                      {new Date(log.timestamp).toLocaleString()}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

    </div>
  );
};
