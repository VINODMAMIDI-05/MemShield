from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    name: str
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(min_length=6)


class UserResponse(UserBase):
    id: str
    role: str
    created_at: datetime
    last_login: Optional[datetime] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


class SettingResponse(BaseModel):
    id: str
    user_id: str
    protection_enabled: bool
    detection_mode: str
    processing_mode: str
    notification_enabled: bool


class SettingUpdate(BaseModel):
    protection_enabled: Optional[bool] = None
    detection_mode: Optional[str] = None
    processing_mode: Optional[str] = None
    notification_enabled: Optional[bool] = None


class PolicyBase(BaseModel):
    scope: str = "USER"
    data_type: str
    sensitivity: str
    privacy_level: Optional[str] = None
    destination: str = "AI"
    action: str
    enabled: bool = True


class PolicyCreate(PolicyBase):
    pass


class PolicyUpdate(BaseModel):
    scope: Optional[str] = None
    data_type: Optional[str] = None
    sensitivity: Optional[str] = None
    privacy_level: Optional[str] = None
    destination: Optional[str] = None
    action: Optional[str] = None
    enabled: Optional[bool] = None


class PolicyResponse(PolicyBase):
    id: str
    owner_id: str
    created_at: datetime


class SessionBase(BaseModel):
    source: str


class SessionCreate(SessionBase):
    pass


class SessionResponse(SessionBase):
    id: str
    user_id: str
    status: str
    started_at: datetime
    ended_at: Optional[datetime] = None
    total_detected: int = 0
    total_masked: int = 0
    total_blocked: int = 0


class DetectionEventResponse(BaseModel):
    id: str
    request_id: Optional[str] = None
    session_id: str
    data_type: str
    sensitivity: str
    privacy_level: Optional[str] = None
    destination: Optional[str] = None
    confidence: float
    risk_score: float
    action: str
    source: str
    created_at: datetime


class SanitizedContentResponse(BaseModel):
    id: str
    request_id: Optional[str] = None
    session_id: str
    destination: Optional[str] = None
    content: str
    content_type: str
    created_at: datetime


class AuditLogResponse(BaseModel):
    id: str
    user_id: str
    session_id: Optional[str] = None
    request_id: Optional[str] = None
    field_name: Optional[str] = None
    event_type: str
    action: str
    data_type: Optional[str] = None
    privacy_level: Optional[str] = None
    destination: Optional[str] = None
    processing_status: Optional[str] = None
    risk_level: Optional[str] = None
    sha256_hash: Optional[str] = None
    timestamp: datetime
    metadata: Optional[Dict[str, Any]] = None


class DashboardStats(BaseModel):
    protection_status: str
    total_detected: int
    total_masked: int
    total_blocked: int
    active_sessions: int
    recent_events: List[AuditLogResponse] = []
