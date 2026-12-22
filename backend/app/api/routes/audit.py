from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo.errors import PyMongoError

from app.api.deps import get_current_user
from app.db.mongodb import get_database, get_mongo_audit_logs, serialize_doc
from app.repositories.interfaces import AuditRepository
from app.repositories.provider import get_audit_repository, get_persistence_mode
from app.schemas.db_schemas import AuditLogResponse

router = APIRouter()


@router.get("")
async def list_audit_logs(
    destination: Optional[str] = Query(default=None),
    privacy_level: Optional[str] = Query(default=None),
    action: Optional[str] = Query(default=None),
    request_id: Optional[str] = Query(default=None),
    limit: int = Query(default=100, le=500),
    audit_repo: AuditRepository = Depends(get_audit_repository),
) -> Dict[str, Any]:
    """
    List sanitized privacy middleware audit records via AuditRepository.
    Currently backed by TEMPORARY in-memory storage until Dev 1 wires MongoDB.
    """
    records = await audit_repo.list_records(
        destination=destination,
        privacy_level=privacy_level,
        action=action,
        request_id=request_id,
        limit=limit,
    )
    return {
        "records": records,
        "total": len(records),
        "persistence_mode": get_persistence_mode(),
        "note": (
            "Temporary in-memory audit records (lost on restart). "
            "MongoDB persistence will be integrated by Dev 1."
        ),
    }


@router.get("/atlas", response_model=List[Dict[str, Any]])
async def list_mongo_audit_logs(
    limit: int = Query(default=50, le=100),
    session_id: Optional[str] = None,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Retrieve MongoDB-persisted audit records for the authenticated user (Dev 1 boundary)."""
    try:
        return await get_mongo_audit_logs(
            db,
            user_id=current_user["id"],
            limit=limit,
            session_id=session_id,
        )
    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve MongoDB audit logs.",
        )


@router.get("/{id}", response_model=AuditLogResponse)
async def get_audit_log(
    id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    log = await db.audit_logs.find_one({"id": id, "user_id": current_user["id"]})
    if not log:
        raise HTTPException(status_code=404, detail="Audit log not found")
    return serialize_doc(log)
