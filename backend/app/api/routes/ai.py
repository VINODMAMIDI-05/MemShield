from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from pydantic import BaseModel
from pymongo.errors import PyMongoError

from app.api.deps import get_current_user
from app.db.mongodb import (
    get_database,
    get_mongo_ai_memories,
    save_audit_log,
    save_mongo_ai_memory,
    utc_now,
)
from app.engine.pipeline import ProtectionPipeline
from app.integrations.ai.gateway import AIGateway
from app.models.documents import RequestDocument, SanitizedContentDocument

router = APIRouter()
pipeline = ProtectionPipeline()


class AIRequest(BaseModel):
    session_id: str
    prompt: str


@router.post("/process")
async def process_ai_request(
    req: AIRequest,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    user_id = current_user["id"]

    # Verify session ownership
    session = await db.sessions.find_one({"id": req.session_id, "user_id": user_id})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    request_doc = RequestDocument(
        user_id=user_id,
        session_id=session["id"],
        destination="AI",
        source="ai_prompt",
        processing_status="PROCESSING",
    ).model_dump()
    request_id = request_doc["request_id"]

    try:
        await db.requests.insert_one(request_doc)
    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to record AI request.",
        )

    # Step 1 & 2: Input protection check
    input_protection = pipeline.protect(
        content=req.prompt,
        session_id=req.session_id,
        actor_id=user_id,
        source="ai_prompt",
        destination="AI",
    )

    # Fail-closed logic: block prompt if unsafe for AI
    if not input_protection.safe_for_ai:
        try:
            await save_mongo_ai_memory(
                db,
                user_id=user_id,
                session_id=session["id"],
                safe_content="[BLOCKED PROMPT]",
                detections_count=len(input_protection.detections),
                memory_status="POISONING_ATTEMPT_BLOCKED",
                vector_indexed=False,
                metadata={"source": "ai_prompt", "reason": "Disallowed credentials"},
            )
            await save_audit_log(
                db,
                user_id=user_id,
                session_id=session["id"],
                request_id=request_id,
                event_type="AI_PROMPT_BLOCKED",
                action="BLOCK",
                destination="AI",
                processing_status="BLOCKED",
                risk_level="CRITICAL",
                metadata={"detections_count": len(input_protection.detections)},
            )
            await db.requests.update_one(
                {"request_id": request_id},
                {"$set": {"processing_status": "BLOCKED", "completed_at": utc_now()}},
            )
        except PyMongoError:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to persist blocked AI request audit log.",
            )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="AI Request Blocked: Prompt contains sensitive entities disallowed by active policy.",
        )

    # Step 3: Forward sanitized content to AI gateway
    ai_raw_response = AIGateway.generate_response(input_protection.safe_content)

    # Step 4: Run AI output protection check
    output_protection = pipeline.protect(
        content=ai_raw_response,
        session_id=req.session_id,
        actor_id=user_id,
        source="ai_response",
        destination="AI",
    )

    try:
        sanitized_doc = SanitizedContentDocument(
            request_id=request_id,
            user_id=user_id,
            session_id=session["id"],
            destination="AI",
            content=output_protection.safe_content,
            content_type="summary",
        ).model_dump()
        await db.sanitized_contents.insert_one(sanitized_doc)

        await save_mongo_ai_memory(
            db,
            user_id=user_id,
            session_id=session["id"],
            safe_content=output_protection.safe_content,
            detections_count=len(input_protection.detections),
            memory_status="SANITIZED_VECTOR_READY",
            vector_indexed=True,
            metadata={"prompt_masked": input_protection.safe_content},
        )
        await save_audit_log(
            db,
            user_id=user_id,
            session_id=session["id"],
            request_id=request_id,
            event_type="AI_PROMPT_PROCESSED",
            action="ALLOW",
            destination="AI",
            processing_status="COMPLETED",
            risk_level="LOW",
            metadata={"detections_count": len(input_protection.detections)},
        )
        await db.requests.update_one(
            {"request_id": request_id},
            {"$set": {"processing_status": "COMPLETED", "completed_at": utc_now()}},
        )
    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to persist AI output to MongoDB.",
        )

    return {
        "prompt_masked": input_protection.safe_content,
        "ai_response": output_protection.safe_content,
        "memory_persisted": True,
    }


@router.get("/memory/atlas", response_model=List[Dict[str, Any]])
async def list_mongo_ai_memories(
    limit: int = Query(default=50, le=100),
    session_id: Optional[str] = None,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Retrieve sanitized AI memory context records for the authenticated user from MongoDB."""
    try:
        return await get_mongo_ai_memories(
            db,
            user_id=current_user["id"],
            limit=limit,
            session_id=session_id,
        )
    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve AI memory records.",
        )
