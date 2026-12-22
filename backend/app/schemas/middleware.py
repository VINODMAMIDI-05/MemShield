from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field


class ScanRequest(BaseModel):
    data: Union[Dict[str, Any], str]


class FieldDetectionResult(BaseModel):
    field_name: str
    data_type: str
    privacy_level: str
    privacy_label: str
    confidence: float
    detector: str
    preview: str
    action: Optional[str] = None
    routing_status: Optional[str] = None


class ScanResponse(BaseModel):
    request_id: str
    detected_fields: List[FieldDetectionResult]
    total_detected: int
    has_critical_fields: bool
    timestamp: str


class SanitizeJSONRequest(BaseModel):
    data: Dict[str, Any]
    destination: str
    session_id: Optional[str] = None


class WorkflowStage(BaseModel):
    stage: str
    status: str
    summary: str


class DestinationResponse(BaseModel):
    destination: str
    status: str  # RECEIVED | PARTIAL_BLOCKED | REJECTED
    confirmation: str
    fields_received: List[str]
    blocked_fields: List[str]
    payload: Dict[str, Any]
    timestamp: str


class AuditRecord(BaseModel):
    id: str
    request_id: str
    field_name: str
    data_type: str
    privacy_level: str
    destination: str
    protection_action: str
    status: str
    persistence_mode: str = "IN_MEMORY_TEMP"
    timestamp: str


class MiddlewareProcessResponse(BaseModel):
    request_id: str
    destination: str
    workflow: List[WorkflowStage]
    detected_fields: List[FieldDetectionResult]
    privacy_levels: Dict[str, str]
    protection_actions: Dict[str, str]
    protected_output: Dict[str, Any]
    destination_response: DestinationResponse
    blocked_fields: List[str]
    audit_status: str
    persistence_mode: str = "IN_MEMORY_TEMP"
    audit_entries: List[AuditRecord] = Field(default_factory=list)
    timestamp: str


class PolicyMatrixRow(BaseModel):
    data_type: str
    privacy_level: str
    privacy_label: str
    bank: str
    ai: str
    analytics: str


class DashboardStatsResponse(BaseModel):
    total_requests: int
    total_sensitive_detected: int
    total_protected_fields: int
    total_blocked_fields: int
    bank_requests: int
    ai_requests: int
    analytics_requests: int
    recent_activity: List[AuditRecord]
    persistence_mode: str = "IN_MEMORY_TEMP"
    note: str
