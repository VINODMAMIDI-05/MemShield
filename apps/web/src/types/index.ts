export type DataType =
  | "GENERAL"
  | "EMAIL"
  | "PHONE"
  | "ACCOUNT_NUMBER"
  | "AMOUNT"
  | "OTP"
  | "PIN"
  | "PASSWORD"
  | "AADHAAR"
  | "PAN"
  | "CREDIT_CARD"
  | "API_KEY"
  | "AUTH_TOKEN"
  | "PRIVATE_KEY"
  | "ADDRESS"
  | "HEALTH_RECORD"
  | "BANK_ACCOUNT"
  | "PERSONAL_IDENTIFIER";

export type PrivacyLevel = "PL1" | "PL2" | "PL3" | "PL4";

export type Destination = "BANK" | "AI" | "ANALYTICS";

export type PolicyAction =
  | "ALLOW"
  | "MASK"
  | "TOKENIZE"
  | "ANONYMIZE"
  | "PSEUDONYMIZE"
  | "BLOCK";

export type ThemeMode = "cyber" | "indigo" | "emerald" | "light";

export interface PrivacyLevelInfo {
  level: PrivacyLevel;
  name: string;
  description: string;
  examples: string[];
}

export interface PolicyMatrixRow {
  data_type: string;
  privacy_level: PrivacyLevel;
  privacy_label: string;
  bank: PolicyAction;
  ai: PolicyAction;
  analytics: PolicyAction;
}

export interface PolicyMatrixResponse {
  disclaimer: string;
  destinations: Destination[];
  privacy_levels: PrivacyLevelInfo[];
  matrix: PolicyMatrixRow[];
  source: "BACKEND" | "DEMO_FALLBACK";
}

export interface FieldDetection {
  field_name: string;
  data_type: string;
  privacy_level: PrivacyLevel;
  privacy_label: string;
  confidence: number;
  detector: string;
  preview: string;
  action?: PolicyAction;
  routing_status?: string;
}

export interface WorkflowStage {
  stage: string;
  status: string;
  summary: string;
}

export interface DestinationResult {
  destination: Destination;
  status: string;
  confirmation: string;
  fields_received: string[];
  blocked_fields: string[];
  payload: Record<string, unknown>;
  timestamp: string;
}

export interface AuditRecord {
  id: string;
  request_id: string;
  field_name: string;
  data_type: string;
  privacy_level: PrivacyLevel;
  destination: Destination;
  protection_action: PolicyAction;
  status: string;
  persistence_mode?: string;
  timestamp: string;
}

export interface MiddlewareProcessResponse {
  request_id: string;
  destination: Destination;
  workflow: WorkflowStage[];
  detected_fields: FieldDetection[];
  privacy_levels: Record<string, PrivacyLevel>;
  protection_actions: Record<string, PolicyAction>;
  protected_output: Record<string, unknown>;
  destination_response: DestinationResult;
  blocked_fields: string[];
  audit_status: string;
  persistence_mode: string;
  audit_entries: AuditRecord[];
  timestamp: string;
}

export interface DestinationSimulatorInfo {
  id: Destination;
  name: string;
  description: string;
  mode: string;
}

export interface DestinationDelivery {
  request_id: string;
  destination: Destination;
  status: string;
  confirmation: string;
  fields_received: string[];
  blocked_fields: string[];
  payload: Record<string, unknown>;
  persistence_mode?: string;
  timestamp: string;
}

export interface DestinationsPayload {
  destinations: DestinationSimulatorInfo[];
  deliveries: Record<string, DestinationDelivery[]>;
  persistence_mode: string;
  note: string;
  source: "BACKEND" | "DEMO_FALLBACK";
}

export interface DashboardStatsResponse {
  total_requests: number;
  total_sensitive_detected: number;
  total_protected_fields: number;
  total_blocked_fields: number;
  bank_requests: number;
  ai_requests: number;
  analytics_requests: number;
  recent_activity: AuditRecord[];
  persistence_mode: string;
  note: string;
  source: "BACKEND" | "DEMO_FALLBACK";
}

export interface AuditListResponse {
  records: AuditRecord[];
  total: number;
  persistence_mode: string;
  note: string;
  source: "BACKEND" | "DEMO_FALLBACK";
}

export interface HealthStatus {
  status: string;
  service: string;
  engine_status: string;
  persistence_mode: string;
  mongodb_status: string;
  connected: boolean;
}
