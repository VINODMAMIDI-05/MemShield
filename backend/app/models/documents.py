"""
MongoDB document validation models and builders for MemShield-UPI.
Replaces legacy SQLAlchemy ORM models.
"""
import uuid
from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, EmailStr, Field

from app.db.mongodb import utc_now


def generate_id(prefix: str = "") -> str:
    uid = str(uuid.uuid4())
    return f"{prefix}{uid}" if prefix else uid


class UserDocument(BaseModel):
    id: str = Field(default_factory=generate_id)
    name: str
    email: EmailStr
    password_hash: str
    role: str = "USER"
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    last_login: Optional[datetime] = None


class SettingDocument(BaseModel):
    id: str = Field(default_factory=generate_id)
    user_id: str
    protection_enabled: bool = True
    detection_mode: str = "standard"
    processing_mode: str = "realtime"
    notification_enabled: bool = True
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class SessionDocument(BaseModel):
    id: str = Field(default_factory=generate_id)
    user_id: str
    source: str
    status: str = "CREATED"
    started_at: datetime = Field(default_factory=utc_now)
    ended_at: Optional[datetime] = None
    total_detected: int = 0
    total_masked: int = 0
    total_blocked: int = 0


class PolicyRuleDocument(BaseModel):
    id: str = Field(default_factory=generate_id)
    owner_id: str
    scope: str = "USER"
    data_type: str
    sensitivity: str
    privacy_level: Optional[str] = None
    destination: str = "AI"
    action: str
    enabled: bool = True
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class RequestDocument(BaseModel):
    request_id: str = Field(default_factory=lambda: f"req_{uuid.uuid4().hex[:12]}")
    user_id: str
    session_id: str
    destination: str = "AI"
    source: str = "text"
    processing_status: str = "PENDING"
    created_at: datetime = Field(default_factory=utc_now)
    completed_at: Optional[datetime] = None


class DetectionEventDocument(BaseModel):
    id: str = Field(default_factory=generate_id)
    request_id: str
    user_id: str
    session_id: str
    data_type: str
    sensitivity: str
    privacy_level: Optional[str] = None
    destination: str = "AI"
    confidence: float
    risk_score: float
    action: str
    source: str
    created_at: datetime = Field(default_factory=utc_now)


class SanitizedContentDocument(BaseModel):
    id: str = Field(default_factory=generate_id)
    request_id: Optional[str] = None
    user_id: str
    session_id: str
    destination: str = "AI"
    content: str
    content_type: str = "text"
    created_at: datetime = Field(default_factory=utc_now)


class AuditLogDocument(BaseModel):
    id: str = Field(default_factory=generate_id)
    user_id: str
    session_id: Optional[str] = None
    request_id: Optional[str] = None
    field_name: Optional[str] = None
    event_type: str
    action: str
    data_type: Optional[str] = None
    privacy_level: Optional[str] = None
    destination: Optional[str] = None
    processing_status: str = "PROCESSED"
    risk_level: str = "MEDIUM"
    metadata: Dict[str, Any] = Field(default_factory=dict)
    ip_address: Optional[str] = None
    sha256_hash: Optional[str] = None
    timestamp: datetime = Field(default_factory=utc_now)
