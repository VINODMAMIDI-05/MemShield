from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import DESCENDING
from pymongo.errors import PyMongoError

from app.api.deps import get_current_user
from app.db.mongodb import get_database, serialize_doc
from app.repositories.interfaces import AuditRepository, RequestRepository
from app.repositories.provider import (
    get_audit_repository,
    get_persistence_mode,
    get_request_repository,
)
from app.schemas.db_schemas import DashboardStats
from app.schemas.middleware import DashboardStatsResponse

router = APIRouter()


@router.get("/stats", response_model=DashboardStatsResponse)
async def get_middleware_dashboard_stats(
    request_repo: RequestRepository = Depends(get_request_repository),
    audit_repo: AuditRepository = Depends(get_audit_repository),
):
    """
    MemShield-UPI dashboard statistics backed by Repository interfaces.
    Currently uses TEMPORARY in-memory storage until Dev 1 wires MongoDB.
    """
    stats = await request_repo.get_stats()
    recent = await audit_repo.list_records(limit=10)
    return DashboardStatsResponse(
        total_requests=stats["total_requests"],
        total_sensitive_detected=stats["total_sensitive_detected"],
        total_protected_fields=stats["total_protected_fields"],
        total_blocked_fields=stats["total_blocked_fields"],
        bank_requests=stats["bank_requests"],
        ai_requests=stats["ai_requests"],
        analytics_requests=stats["analytics_requests"],
        recent_activity=recent,
        persistence_mode=get_persistence_mode(),
        note="Temporary in-memory statistics (resets on restart until MongoDB is integrated by Dev 1).",
    )


@router.get("", response_model=DashboardStats)
async def get_dashboard_data(
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Legacy MongoDB-backed user dashboard stats endpoint (retained for Dev 1)."""
    user_id = current_user["id"]
    try:
        settings_doc = await db.settings.find_one({"user_id": user_id})
        protection_status = (
            "ACTIVE" if (settings_doc and settings_doc.get("protection_enabled", True)) else "OFF"
        )

        agg_pipeline = [
            {"$match": {"user_id": user_id}},
            {
                "$group": {
                    "_id": None,
                    "detected": {"$sum": {"$ifNull": ["$total_detected", 0]}},
                    "masked": {"$sum": {"$ifNull": ["$total_masked", 0]}},
                    "blocked": {"$sum": {"$ifNull": ["$total_blocked", 0]}},
                }
            },
        ]
        agg_results = await db.sessions.aggregate(agg_pipeline).to_list(length=1)
        if agg_results:
            total_detected = int(agg_results[0].get("detected", 0))
            total_masked = int(agg_results[0].get("masked", 0))
            total_blocked = int(agg_results[0].get("blocked", 0))
        else:
            total_detected = 0
            total_masked = 0
            total_blocked = 0

        active_sessions = await db.sessions.count_documents(
            {"user_id": user_id, "status": {"$in": ["ACTIVE", "PROCESSING"]}}
        )

        cursor = db.audit_logs.find({"user_id": user_id}).sort("timestamp", DESCENDING).limit(10)
        recent_docs = await cursor.to_list(length=10)
        recent_events = [serialize_doc(doc) for doc in recent_docs if doc is not None]

    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to load dashboard statistics.",
        )

    return DashboardStats(
        protection_status=protection_status,
        total_detected=total_detected,
        total_masked=total_masked,
        total_blocked=total_blocked,
        active_sessions=active_sessions,
        recent_events=recent_events,
    )
