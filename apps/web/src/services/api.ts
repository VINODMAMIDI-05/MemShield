import type {
  AuditListResponse,
  DashboardStatsResponse,
  Destination,
  DestinationsPayload,
  HealthStatus,
  MiddlewareProcessResponse,
  PolicyMatrixResponse,
} from '../types';
import {
  ACADEMIC_DISCLAIMER,
  DEMO_AUDIT_RECORDS,
  DEMO_DASHBOARD_STATS,
  DEMO_DELIVERIES,
  DEMO_DESTINATIONS,
  DEMO_POLICY_MATRIX,
  DEMO_PRIVACY_LEVELS,
} from '../data/mockData';

const rawApiUrl = (import.meta.env.VITE_API_URL || "http://localhost:8000").replace(/\/$/, "");
const API_BASE = rawApiUrl.endsWith("/api/v1") ? rawApiUrl.slice(0, -7) : rawApiUrl;

export const api = {
  getBaseUrl(): string {
    return API_BASE;
  },

  async checkHealth(): Promise<HealthStatus> {
    try {
      const res = await fetch(`${API_BASE}/api/health`);
      if (!res.ok) {
        throw new Error(`HTTP ${res.status}`);
      }
      const data = await res.json();
      return {
        status: data.status || "healthy",
        service: data.service || "MemShield-UPI",
        engine_status: data.engine_status || "active",
        persistence_mode: data.persistence_mode || "IN_MEMORY_TEMP",
        mongodb_status: data.mongodb_status || "not_connected",
        connected: true,
      };
    } catch {
      return {
        status: "offline",
        service: "MemShield-UPI",
        engine_status: "unreachable",
        persistence_mode: "TEMPORARY_DEMO_DATA",
        mongodb_status: "not_connected",
        connected: false,
      };
    }
  },

  async getDashboardStats(): Promise<DashboardStatsResponse> {
    try {
      const res = await fetch(`${API_BASE}/api/v1/dashboard/stats`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      return { ...data, source: "BACKEND" };
    } catch {
      return { ...DEMO_DASHBOARD_STATS, source: "DEMO_FALLBACK" };
    }
  },

  async getPolicies(): Promise<PolicyMatrixResponse> {
    try {
      const res = await fetch(`${API_BASE}/api/v1/policies`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      return { ...data, source: "BACKEND" };
    } catch {
      return {
        disclaimer: ACADEMIC_DISCLAIMER,
        destinations: ["BANK", "AI", "ANALYTICS"],
        privacy_levels: DEMO_PRIVACY_LEVELS,
        matrix: DEMO_POLICY_MATRIX,
        source: "DEMO_FALLBACK",
      };
    }
  },

  async getDestinations(): Promise<DestinationsPayload> {
    try {
      const res = await fetch(`${API_BASE}/api/v1/destinations`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      return { ...data, source: "BACKEND" };
    } catch {
      return {
        destinations: DEMO_DESTINATIONS,
        deliveries: DEMO_DELIVERIES,
        persistence_mode: "TEMPORARY_DEMO_DATA",
        note: "Temporary demo data — FastAPI backend is offline. Start backend to receive live simulator deliveries.",
        source: "DEMO_FALLBACK",
      };
    }
  },

  async getAuditLogs(filters?: {
    destination?: string;
    privacy_level?: string;
    action?: string;
  }): Promise<AuditListResponse> {
    try {
      const params = new URLSearchParams();
      if (filters?.destination && filters.destination !== "ALL") params.set("destination", filters.destination);
      if (filters?.privacy_level && filters.privacy_level !== "ALL") params.set("privacy_level", filters.privacy_level);
      if (filters?.action && filters.action !== "ALL") params.set("action", filters.action);
      const qs = params.toString();
      const res = await fetch(`${API_BASE}/api/v1/audit${qs ? `?${qs}` : ""}`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      return { ...data, source: "BACKEND" };
    } catch {
      let rows = [...DEMO_AUDIT_RECORDS];
      if (filters?.destination && filters.destination !== "ALL") {
        rows = rows.filter(r => r.destination === filters.destination);
      }
      if (filters?.privacy_level && filters.privacy_level !== "ALL") {
        rows = rows.filter(r => r.privacy_level === filters.privacy_level);
      }
      if (filters?.action && filters.action !== "ALL") {
        rows = rows.filter(r => r.protection_action === filters.action);
      }
      return {
        records: rows,
        total: rows.length,
        persistence_mode: "TEMPORARY_DEMO_DATA",
        note: "Temporary demo audit data — FastAPI backend is offline. MongoDB persistence will be integrated by Dev 1.",
        source: "DEMO_FALLBACK",
      };
    }
  },

  async protectData(
    data: Record<string, unknown>,
    destination: Destination
  ): Promise<MiddlewareProcessResponse> {
    // NEVER return fake mock responses pretending to be backend protection results!
    const res = await fetch(`${API_BASE}/api/v1/protection/sanitize`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ data, destination }),
    });

    if (!res.ok) {
      let message = `Backend request failed (HTTP ${res.status})`;
      try {
        const err = await res.json();
        if (err?.detail) message = err.detail;
      } catch {
        // ignore JSON parse failure
      }
      throw new Error(message);
    }

    return await res.json();
  },
};
