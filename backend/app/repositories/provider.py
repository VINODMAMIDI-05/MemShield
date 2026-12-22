"""
Single dependency injection point for MemShield-UPI repositories.

DEV 1 HANDOVER:
Currently returns TEMPORARY in-memory singletons so the middleware can run and be
demonstrated before MongoDB persistence is wired. When MongoDB repositories are ready,
update ONLY these provider functions to return your MongoDB repository implementations.
"""
from app.repositories.interfaces import (
    AuditRepository,
    DestinationLogRepository,
    RequestRepository,
)
from app.repositories.memory import (
    InMemoryAuditRepository,
    InMemoryDestinationLogRepository,
    InMemoryRequestRepository,
    PERSISTENCE_MODE,
)

_audit_repo = InMemoryAuditRepository()
_request_repo = InMemoryRequestRepository()
_destination_log_repo = InMemoryDestinationLogRepository()


def get_persistence_mode() -> str:
    return PERSISTENCE_MODE


def get_audit_repository() -> AuditRepository:
    return _audit_repo


def get_request_repository() -> RequestRepository:
    return _request_repo


def get_destination_log_repository() -> DestinationLogRepository:
    return _destination_log_repo


def reset_in_memory_repositories() -> None:
    """Helper for automated tests to isolate state between test runs."""
    _audit_repo._records.clear()
    _request_repo._requests.clear()
    _destination_log_repo._deliveries.clear()
