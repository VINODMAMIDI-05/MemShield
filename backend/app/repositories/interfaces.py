"""
Abstract repository interfaces for MemShield-UPI.

DEV 1 HANDOVER BOUNDARY:
Implement these ABCs using MongoDB (Motor async driver) in a new module
(e.g., `app/repositories/mongo.py`) and swap them in `app/repositories/provider.py`.
Core detection, classification, policy, protection, and simulator services do NOT
need to change when MongoDB is wired in.
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class AuditRepository(ABC):
    """Stores privacy middleware audit records (NO raw OTP, PIN, password, or sensitive values)."""

    @abstractmethod
    async def save_many(self, records: List[Dict[str, Any]]) -> None:
        """Persist a batch of sanitized audit log records."""
        pass

    @abstractmethod
    async def list_records(
        self,
        destination: Optional[str] = None,
        privacy_level: Optional[str] = None,
        action: Optional[str] = None,
        request_id: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """List audit log records sorted newest first."""
        pass

    @abstractmethod
    async def count_by_action(self) -> Dict[str, int]:
        """Return counts grouped by protection_action (ALLOW, MASK, TOKENIZE, ANONYMIZE, PSEUDONYMIZE, BLOCK)."""
        pass


class RequestRepository(ABC):
    """Stores high-level middleware request metadata (NO raw input payloads)."""

    @abstractmethod
    async def save_request(self, record: Dict[str, Any]) -> None:
        """Persist a processed request summary."""
        pass

    @abstractmethod
    async def get_stats(self) -> Dict[str, int]:
        """Return total_requests, bank_requests, ai_requests, analytics_requests, total_sensitive_detected, total_protected_fields, total_blocked_fields."""
        pass


class DestinationLogRepository(ABC):
    """Stores ONLY the permitted protected payloads actually delivered to each local simulator."""

    @abstractmethod
    async def save_delivery(self, record: Dict[str, Any]) -> None:
        """Persist a simulator receipt (blocked fields must NOT be inside `payload`)."""
        pass

    @abstractmethod
    async def list_deliveries(
        self,
        destination: Optional[str] = None,
        limit: int = 20,
    ) -> List[Dict[str, Any]]:
        """Return recent deliveries per destination (newest first)."""
        pass
