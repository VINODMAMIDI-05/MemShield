from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from pydantic import BaseModel
from pymongo.errors import PyMongoError

from app.api.deps import get_current_user
from app.db.mongodb import get_database, save_audit_log, save_mongo_ai_memory, utc_now
from app.engine.orchestrator import MiddlewareOrchestrator
from app.engine.pipeline import ProtectionPipeline
from app.models.documents import (
    DetectionEventDocument,
    RequestDocument,
    SanitizedContentDocument,
)
from app.repositories.interfaces import (
    AuditRepository,
    DestinationLogRepository,
    RequestRepository,
)
from app.repositories.provider import (
    get_audit_repository,
    get_destination_log_repository,
    get_persistence_mode,
    get_request_repository,
)
from app.schemas.enums import DataType, PolicyAction
from app.schemas.middleware import MiddlewareProcessResponse, SanitizeJSONRequest
from app.schemas.protection import ProtectionResult

router = APIRouter()
pipeline = ProtectionPipeline()


class SanitizeRequest(BaseModel):
    session_id: str
    content: str
    source: str
    destination: str = "AI"


@router.post("/sanitize", response_model=MiddlewareProcessResponse)
async def sanitize_json_payload(
    req: SanitizeJSONRequest,
    audit_repo: AuditRepository = Depends(get_audit_repository),
    request_repo: RequestRepository = Depends(get_request_repository),
    dest_repo: DestinationLogRepository = Depends(get_destination_log_repository),
):
    """
    Primary MemShield-UPI middleware endpoint.
    Executes: DETECT → CLASSIFY → DECIDE → PROTECT → ROUTE → AUDIT.
    Database-agnostic via Repository interfaces (temporary in-memory until Dev 1 integrates MongoDB).
    """
    orchestrator = MiddlewareOrchestrator(
        audit_repo=audit_repo,
        request_repo=request_repo,
        destination_log_repo=dest_repo,
        persistence_mode=get_persistence_mode(),
    )
    try:
        return await orchestrator.process(data=req.data, destination_raw=req.destination)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.post("/sanitize-text", response_model=ProtectionResult)
async def sanitize_text_legacy(
    req: SanitizeRequest,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """
    Legacy raw-text sanitization endpoint persisted directly via MongoDB (Dev 1 boundary).
    Retained so Phase 1 MongoDB session flow remains intact.
    """
    session = await db.sessions.find_one(
        {"id": req.session_id, "user_id": current_user["id"]}
    )
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found",
        )

    destination = req.destination.upper() if req.destination else "AI"

    policy_cursor = db.policy_rules.find(
        {"owner_id": current_user["id"], "enabled": True}
    )
    db_policies = await policy_cursor.to_list(length=500)
    custom_policies = {}
    for p in db_policies:
        try:
            custom_policies[DataType(p["data_type"])] = PolicyAction(p["action"])
        except (ValueError, KeyError):
            continue

    request_doc = RequestDocument(
        user_id=current_user["id"],
        session_id=session["id"],
        destination=destination,
        source=req.source,
        processing_status="PROCESSING",
    ).model_dump()

    try:
        await db.requests.insert_one(request_doc)
    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create request record.",
        )

    request_id = request_doc["request_id"]

    result = pipeline.protect(
        content=req.content,
        session_id=req.session_id,
        actor_id=current_user["id"],
        source=req.source,
        destination=destination,
        custom_policies=custom_policies,
    )

    if not result.safe_for_ai and result.safe_content.startswith("[PROTECTION ERROR"):
        await db.requests.update_one(
            {"request_id": request_id},
            {"$set": {"processing_status": "ERROR", "completed_at": utc_now()}},
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Protection failed",
        )

    detected_count = 0
    masked_count = 0
    blocked_count = 0
    processing_status = "BLOCKED" if result.blocked else "COMPLETED"

    try:
        detection_docs = []
        for det in result.detections:
            det_doc = DetectionEventDocument(
                request_id=request_id,
                user_id=current_user["id"],
                session_id=session["id"],
                data_type=det.type.value,
                sensitivity=det.sensitivity.value,
                destination=destination,
                confidence=det.confidence,
                risk_score=0.9 if det.sensitivity.value == "HIGHLY_CONFIDENTIAL" else 0.6,
                action=det.action.value,
                source="Pipeline",
            ).model_dump()
            detection_docs.append(det_doc)

            detected_count += 1
            if det.action == PolicyAction.MASK:
                masked_count += 1
                event_type = "SENSITIVE_DATA_MASKED"
                risk_level = "MEDIUM"
            elif det.action == PolicyAction.BLOCK:
                blocked_count += 1
                event_type = "SENSITIVE_DATA_BLOCKED"
                risk_level = "CRITICAL"
            else:
                event_type = "SENSITIVE_DATA_ALLOWED"
                risk_level = "LOW"

            await save_audit_log(
                db,
                user_id=current_user["id"],
                session_id=session["id"],
                request_id=request_id,
                event_type=event_type,
                action=det.action.value,
                data_type=det.type.value,
                destination=destination,
                processing_status=processing_status,
                risk_level=risk_level,
                metadata={"confidence": det.confidence, "source": req.source},
            )

        if detection_docs:
            await db.detection_events.insert_many(detection_docs)

        sanitized_doc = SanitizedContentDocument(
            request_id=request_id,
            user_id=current_user["id"],
            session_id=session["id"],
            destination=destination,
            content=result.safe_content,
            content_type=req.source,
        ).model_dump()
        await db.sanitized_contents.insert_one(sanitized_doc)

        await save_mongo_ai_memory(
            db,
            user_id=current_user["id"],
            session_id=session["id"],
            safe_content=result.safe_content,
            detections_count=detected_count,
            memory_status="DE_IDENTIFIED_VECTOR_READY" if result.safe_for_ai else "MEMORY_POISON_BLOCKED",
            vector_indexed=result.safe_for_ai,
            metadata={"source": req.source, "risk": result.risk, "destination": destination},
        )

        await db.requests.update_one(
            {"request_id": request_id},
            {"$set": {"processing_status": processing_status, "completed_at": utc_now()}},
        )

        update_ops: Dict[str, Any] = {
            "$inc": {
                "total_detected": detected_count,
                "total_masked": masked_count,
                "total_blocked": blocked_count,
            }
        }
        if session.get("status") == "CREATED":
            update_ops["$set"] = {"status": "ACTIVE"}
        await db.sessions.update_one({"id": session["id"], "user_id": current_user["id"]}, update_ops)

    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to persist protection results to MongoDB.",
        )

    return result
