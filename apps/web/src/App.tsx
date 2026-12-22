import { useState, useEffect, useCallback } from 'react';
import type {
  AuditListResponse,
  DashboardStatsResponse,
  DestinationsPayload,
  HealthStatus,
  PolicyMatrixResponse,
  ThemeMode,
} from './types';
import { api } from './services/api';

// Layout Components
import { Header } from './components/Header';
import { Sidebar } from './components/Sidebar';
import { DataFlowBanner } from './components/DataFlowBanner';

// Required MemShield-UPI Pages
import { OverviewTab } from './components/tabs/OverviewTab';
import { ProtectionPlaygroundTab } from './components/tabs/ProtectionPlaygroundTab';
import { ClassificationTab } from './components/tabs/ClassificationTab';
import { PoliciesTab } from './components/tabs/PoliciesTab';
import { DestinationsTab } from './components/tabs/DestinationsTab';
import { AuditLogsTab } from './components/tabs/AuditLogsTab';
import { SettingsTab } from './components/tabs/SettingsTab';

export default function App() {
  // Theme State (preserved from existing app)
  const [theme, setTheme] = useState<ThemeMode>(() => {
    return (localStorage.getItem("memshield_theme") as ThemeMode) || "cyber";
  });

  const handleSelectTheme = (newTheme: ThemeMode) => {
    setTheme(newTheme);
    localStorage.setItem("memshield_theme", newTheme);
    document.documentElement.setAttribute("data-theme", newTheme);
  };

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  // Navigation
  const [activeTab, setActiveTab] = useState<string>("overview");

  // Shared Backend Data
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [stats, setStats] = useState<DashboardStatsResponse | null>(null);
  const [policyData, setPolicyData] = useState<PolicyMatrixResponse | null>(null);
  const [destinationsData, setDestinationsData] = useState<DestinationsPayload | null>(null);
  const [auditData, setAuditData] = useState<AuditListResponse | null>(null);

  const loadAllData = useCallback(async () => {
    const [h, s, p, d, a] = await Promise.all([
      api.checkHealth(),
      api.getDashboardStats(),
      api.getPolicies(),
      api.getDestinations(),
      api.getAuditLogs(),
    ]);
    setHealth(h);
    setStats(s);
    setPolicyData(p);
    setDestinationsData(d);
    setAuditData(a);
  }, []);

  useEffect(() => {
    loadAllData();
  }, [loadAllData]);

  return (
    <div className="min-h-screen bg-[#070914] text-slate-100 flex overflow-hidden font-sans">

      <Sidebar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        health={health}
      />

      <main className="flex-1 flex flex-col min-w-0 h-screen overflow-hidden relative z-10">

        <Header
          activeTab={activeTab}
          onRefresh={loadAllData}
          onLaunchSimulator={() => setActiveTab("playground")}
          health={health}
          currentTheme={theme}
          onSelectTheme={handleSelectTheme}
        />

        <div className="flex-1 overflow-y-auto p-6 sm:p-8 relative">

          <DataFlowBanner
            totalRequests={stats?.total_requests ?? 0}
            totalProtected={stats?.total_protected_fields ?? 0}
            totalBlocked={stats?.total_blocked_fields ?? 0}
            connected={health?.connected ?? false}
          />

          {activeTab === "overview" && (
            <OverviewTab
              stats={stats}
              onNavigateTab={setActiveTab}
              onLaunchPlayground={() => setActiveTab("playground")}
            />
          )}

          {activeTab === "playground" && (
            <ProtectionPlaygroundTab
              connected={health?.connected ?? false}
              onProcessed={loadAllData}
            />
          )}

          {activeTab === "classification" && (
            <ClassificationTab levels={policyData?.privacy_levels ?? []} />
          )}

          {activeTab === "policies" && (
            <PoliciesTab policyData={policyData} />
          )}

          {activeTab === "destinations" && (
            <DestinationsTab
              data={destinationsData}
              onRefresh={loadAllData}
            />
          )}

          {activeTab === "audit" && (
            <AuditLogsTab
              auditData={auditData}
              onRefresh={loadAllData}
            />
          )}

          {activeTab === "settings" && (
            <SettingsTab
              health={health}
              currentTheme={theme}
              onSelectTheme={handleSelectTheme}
            />
          )}

        </div>
      </main>

    </div>
  );
}
