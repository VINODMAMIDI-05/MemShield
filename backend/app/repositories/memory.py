"""
TEMPORARY IN-MEMORY REPOSITORY IMPLEMENTATIONS.

WARNING:
Data stored here exists ONLY in process memory and is LOST when the server restarts.
Do NOT claim this data is permanently stored.
Dev 1 will replace these with MongoDB implementations wired via `provider.py`.
"""
from typing import Any, Dict, List, Optional

from app.repositories.interfaces import (
    AuditRepository,
    DestinationLogRepository,
    RequestRepository,
)

PERSISTENCE_MODE = "IN_MEMORY_TEMP"


class InMemoryAuditRepository(AuditRepository):
    def __init__(self) -> None:
        self._records: List[Dict[str, Any]] = []

    async def save_many(self, records: List[Dict[str, Any]]) -> None:
        for rec in records:
            self._records.insert(0, {**rec, "persistence_mode": PERSISTENCE_MODE})
        # Cap memory growth during long demo runs
        if len(self._records) > 1000:
            self._records = self._records[:1000]

    async def list_records(
        self,
        destination: Optional[str] = None,
        privacy_level: Optional[str] = None,
        action: Optional[str] = None,
        request_id: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        items = self._records
        if destination:
            dest_u = destination.upper()
            items = [r for r in items if r.get("destination") == dest_u]
        if privacy_level:
            pl_u = privacy_level.upper()
            items = [r for r in items if r.get("privacy_level") == pl_u]
        if action:
            act_u = action.upper()
            items = [r for r in items if r.get("protection_action") == act_u]
        if request_id:
            items = [r for r in items if r.get("request_id") == request_id]
        return items[:limit]

    async def count_by_action(self) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for rec in self._records:
            act = str(rec.get("protection_action", "UNKNOWN"))
            counts[act] = counts.get(act, 0) + 1
        return counts


class InMemoryRequestRepository(RequestRepository):
    def __init__(self) -> None:
        self._requests: List[Dict[str, Any]] = []

    async def save_request(self, record: Dict[str, Any]) -> None:
        self._requests.insert(0, {**record, "persistence_mode": PERSISTENCE_MODE})
        if len(self._requests) > 1000:
            self._requests = self._requests[:1000]

    async def get_stats(self) -> Dict[str, int]:
        stats = {
            "total_requests": len(self._requests),
            "bank_requests": 0,
            "ai_requests": 0,
            "analytics_requests": 0,
            "total_sensitive_detected": 0,
            "total_protected_fields": 0,
            "total_blocked_fields": 0,
        }
        for req in self._requests:
            dest = str(req.get("destination", "")).upper()
            if dest == "BANK":
                stats["bank_requests"] += 1
            elif dest == "AI":
                stats["ai_requests"] += 1
            elif dest == "ANALYTICS":
                stats["analytics_requests"] += 1
            stats["total_sensitive_detected"] += int(req.get("sensitive_detected", 0))
            stats["total_protected_fields"] += int(req.get("protected_fields", 0))
            stats["total_blocked_fields"] += int(req.get("blocked_fields", 0))
        return stats


class InMemoryDestinationLogRepository(DestinationLogRepository):
    def __init__(self) -> None:
        self._deliveries: List[Dict[str, Any]] = []

    async def save_delivery(self, record: Dict[str, Any]) -> None:
        self._deliveries.insert(0, {**record, "persistence_mode": PERSISTENCE_MODE})
        if len(self._deliveries) > 300:
            self._deliveries = self._deliveries[:300]

    async def list_deliveries(
        self,
        destination: Optional[str] = None,
        limit: int = 20,
    ) -> List[Dict[str, Any]]:
        items = self._deliveries
        if destination:
            dest_u = destination.upper()
            items = [d for d in items if d.get("destination") == dest_u]
        return items[:limit]
