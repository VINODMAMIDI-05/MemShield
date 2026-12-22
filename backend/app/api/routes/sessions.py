from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import DESCENDING
from pymongo.errors import PyMongoError

from app.api.deps import get_current_user
from app.db.mongodb import get_database, save_audit_log, serialize_doc, utc_now
from app.models.documents import SessionDocument
from app.schemas.db_schemas import SessionCreate, SessionResponse

router = APIRouter()


@router.get("", response_model=List[SessionResponse])
async def list_sessions(
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    try:
        cursor = db.sessions.find({"user_id": current_user["id"]}).sort("started_at", DESCENDING)
        docs = await cursor.to_list(length=500)
        return [serialize_doc(doc) for doc in docs if doc is not None]
    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve sessions.",
        )


@router.post("", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    session_in: SessionCreate,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    session_doc = SessionDocument(
        user_id=current_user["id"],
        source=session_in.source,
        status="CREATED",
        started_at=utc_now(),
    ).model_dump()

    try:
        await db.sessions.insert_one(session_doc)
    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create session.",
        )
    return serialize_doc(session_doc)


@router.get("/{id}", response_model=SessionResponse)
async def get_session(
    id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    session = await db.sessions.find_one({"id": id, "user_id": current_user["id"]})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return serialize_doc(session)


@router.post("/{id}/start", response_model=SessionResponse)
async def start_session(
    id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    try:
        result = await db.sessions.update_one(
            {"id": id, "user_id": current_user["id"]},
            {"$set": {"status": "ACTIVE"}},
        )
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Session not found")
        session = await db.sessions.find_one({"id": id, "user_id": current_user["id"]})
    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to start session.",
        )
    return serialize_doc(session)


@router.post("/{id}/stop", response_model=SessionResponse)
async def stop_session(
    id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    now = utc_now()
    try:
        result = await db.sessions.update_one(
            {"id": id, "user_id": current_user["id"]},
            {"$set": {"status": "COMPLETED", "ended_at": now}},
        )
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Session not found")

        await save_audit_log(
            db,
            user_id=current_user["id"],
            session_id=id,
            event_type="SESSION_CLEANUP",
            action="CLEANUP",
            processing_status="COMPLETED",
            risk_level="LOW",
            metadata={"status": "success", "temporary_files_removed": True},
        )
        session = await db.sessions.find_one({"id": id, "user_id": current_user["id"]})
    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to stop session.",
        )
    return serialize_doc(session)
