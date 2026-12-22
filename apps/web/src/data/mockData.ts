import type {
  AuditRecord,
  DashboardStatsResponse,
  DestinationDelivery,
  DestinationSimulatorInfo,
  PolicyMatrixRow,
  PrivacyLevelInfo,
} from '../types';

export const ACADEMIC_DISCLAIMER =
  "These are academic demonstration rules for MemShield-UPI using dummy data only — not official banking, NPCI, or regulatory requirements.";

export const SAMPLE_UPI_PAYLOAD = {
  user: {
    name: "Vinod Demo",
    email: "demo@gmail.com",
    phone: "9876543210"
  },
  payment: {
    account_number: "123456789012",
    amount: 2500,
    note: "Hostel fee payment"
  },
  auth: {
    otp: "482910",
    pin: "4321",
    password: "DummyPassword@123"
  }
};

export const DEMO_PRIVACY_LEVELS: PrivacyLevelInfo[] = [
  {
    level: "PL1",
    name: "Low Sensitivity",
    description: "General non-sensitive information that can normally be shared without heavy transformation.",
    examples: ["Name", "Merchant note", "City", "Transaction purpose"]
  },
  {
    level: "PL2",
    name: "Personal Information",
    description: "Personally identifiable contact data that should be masked or anonymized depending on destination.",
    examples: ["Email", "Phone"]
  },
  {
    level: "PL3",
    name: "Financial/Sensitive Information",
    description: "Financial and account-related attributes requiring tokenization, masking, anonymization, or strict scoping.",
    examples: ["Account Number", "Amount"]
  },
  {
    level: "PL4",
    name: "Critical Authentication Information",
    description: "Authentication secrets that must never be forwarded to any downstream destination.",
    examples: ["OTP", "PIN", "Password"]
  }
];

export const DEMO_POLICY_MATRIX: PolicyMatrixRow[] = [
  { data_type: "EMAIL", privacy_level: "PL2", privacy_label: "Personal Information", bank: "MASK", ai: "MASK", analytics: "ANONYMIZE" },
  { data_type: "PHONE", privacy_level: "PL2", privacy_label: "Personal Information", bank: "MASK", ai: "MASK", analytics: "ANONYMIZE" },
  { data_type: "ACCOUNT_NUMBER", privacy_level: "PL3", privacy_label: "Financial/Sensitive Information", bank: "TOKENIZE", ai: "MASK", analytics: "ANONYMIZE" },
  { data_type: "AMOUNT", privacy_level: "PL3", privacy_label: "Financial/Sensitive Information", bank: "ALLOW", ai: "ALLOW", analytics: "ANONYMIZE" },
  { data_type: "OTP", privacy_level: "PL4", privacy_label: "Critical Authentication Information", bank: "BLOCK", ai: "BLOCK", analytics: "BLOCK" },
  { data_type: "PIN", privacy_level: "PL4", privacy_label: "Critical Authentication Information", bank: "BLOCK", ai: "BLOCK", analytics: "BLOCK" },
  { data_type: "PASSWORD", privacy_level: "PL4", privacy_label: "Critical Authentication Information", bank: "BLOCK", ai: "BLOCK", analytics: "BLOCK" }
];

export const DEMO_DESTINATIONS: DestinationSimulatorInfo[] = [
  {
    id: "BANK",
    name: "Bank Simulator",
    description: "Local simulated banking endpoint. Receives permitted tokenized/masked financial fields only (never OTP/PIN/Password).",
    mode: "LOCAL_ACADEMIC_SIMULATOR"
  },
  {
    id: "AI",
    name: "AI Simulator",
    description: "Local simulated AI assistant endpoint. Receives masked/permitted context only (never raw credentials or OTP/PIN/Password).",
    mode: "LOCAL_ACADEMIC_SIMULATOR"
  },
  {
    id: "ANALYTICS",
    name: "Analytics Simulator",
    description: "Local simulated analytics pipeline. Receives anonymized metrics only (no personal/financial raw values or auth secrets).",
    mode: "LOCAL_ACADEMIC_SIMULATOR"
  }
];

export const DEMO_AUDIT_RECORDS: AuditRecord[] = [
  {
    id: "demo_aud_01",
    request_id: "demo_req_1001",
    field_name: "auth.otp",
    data_type: "OTP",
    privacy_level: "PL4",
    destination: "BANK",
    protection_action: "BLOCK",
    status: "BLOCKED_NOT_SENT",
    persistence_mode: "TEMPORARY_DEMO_DATA",
    timestamp: new Date(Date.now() - 1000 * 60 * 5).toISOString()
  },
  {
    id: "demo_aud_02",
    request_id: "demo_req_1001",
    field_name: "payment.account_number",
    data_type: "ACCOUNT_NUMBER",
    privacy_level: "PL3",
    destination: "BANK",
    protection_action: "TOKENIZE",
    status: "FORWARDED",
    persistence_mode: "TEMPORARY_DEMO_DATA",
    timestamp: new Date(Date.now() - 1000 * 60 * 5).toISOString()
  },
  {
    id: "demo_aud_03",
    request_id: "demo_req_1002",
    field_name: "user.email",
    data_type: "EMAIL",
    privacy_level: "PL2",
    destination: "AI",
    protection_action: "MASK",
    status: "FORWARDED",
    persistence_mode: "TEMPORARY_DEMO_DATA",
    timestamp: new Date(Date.now() - 1000 * 60 * 14).toISOString()
  },
  {
    id: "demo_aud_04",
    request_id: "demo_req_1003",
    field_name: "payment.amount",
    data_type: "AMOUNT",
    privacy_level: "PL3",
    destination: "ANALYTICS",
    protection_action: "ANONYMIZE",
    status: "FORWARDED",
    persistence_mode: "TEMPORARY_DEMO_DATA",
    timestamp: new Date(Date.now() - 1000 * 60 * 28).toISOString()
  }
];

export const DEMO_DASHBOARD_STATS: DashboardStatsResponse = {
  total_requests: 3,
  total_sensitive_detected: 12,
  total_protected_fields: 7,
  total_blocked_fields: 3,
  bank_requests: 1,
  ai_requests: 1,
  analytics_requests: 1,
  recent_activity: DEMO_AUDIT_RECORDS,
  persistence_mode: "TEMPORARY_DEMO_DATA",
  note: "Temporary demo data shown because the FastAPI backend is not reachable. Connect the backend to see live results.",
  source: "DEMO_FALLBACK"
};

export const DEMO_DELIVERIES: Record<string, DestinationDelivery[]> = {
  BANK: [],
  AI: [],
  ANALYTICS: []
};
