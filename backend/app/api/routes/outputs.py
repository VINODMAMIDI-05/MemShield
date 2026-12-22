import io
from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ASCENDING

from app.api.deps import get_current_user
from app.db.mongodb import get_database

router = APIRouter()


@router.get("/{session_id}/transcript")
async def get_session_transcript(
    session_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    session = await db.sessions.find_one(
        {"id": session_id, "user_id": current_user["id"]}
    )
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    cursor = db.sanitized_contents.find(
        {
            "session_id": session_id,
            "user_id": current_user["id"],
            "content_type": {"$in": ["transcript", "text"]},
        }
    ).sort("created_at", ASCENDING)
    contents = await cursor.to_list(length=500)

    merged_text = "\n".join([c["content"] for c in contents if c.get("content")])
    return {
        "session_id": session_id,
        "transcript": merged_text or "No transcript content available for this session.",
    }


@router.get("/{session_id}/summary")
async def get_session_summary(
    session_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    session = await db.sessions.find_one(
        {"id": session_id, "user_id": current_user["id"]}
    )
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    cursor = db.sanitized_contents.find(
        {
            "session_id": session_id,
            "user_id": current_user["id"],
            "content_type": "summary",
        }
    ).sort("created_at", ASCENDING)
    contents = await cursor.to_list(length=500)

    merged_text = "\n".join([c["content"] for c in contents if c.get("content")])
    return {
        "session_id": session_id,
        "summary": merged_text or "No summary available for this session.",
    }


@router.post("/{session_id}/pdf")
async def export_session_pdf(
    session_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    session = await db.sessions.find_one(
        {"id": session_id, "user_id": current_user["id"]}
    )
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    cursor = db.sanitized_contents.find(
        {"session_id": session_id, "user_id": current_user["id"]}
    ).sort("created_at", ASCENDING)
    contents = await cursor.to_list(length=500)

    started_at = session.get("started_at")
    date_str = started_at.strftime("%Y-%m-%d %H:%M:%S") if hasattr(started_at, "strftime") else str(started_at)

    # Generate a simple mock PDF text representation (existing behavior preserved for Phase 1)
    pdf_buffer = io.BytesIO()
    pdf_buffer.write(b"%PDF-1.4\n")
    pdf_buffer.write(f"%%Title: MemShield-UPI Session {session_id} Export\n".encode())
    pdf_buffer.write(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    pdf_buffer.write(b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n")
    pdf_buffer.write(b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R >>\nendobj\n")

    stream_content = (
        f"MemShield-UPI Privacy Protection Session Report\n"
        f"Session ID: {session_id}\n"
        f"Date: {date_str}\n"
        f"Status: {session.get('status', 'UNKNOWN')}\n\n"
        f"Summary Statistics:\n"
        f"- Total Entities Detected: {session.get('total_detected', 0)}\n"
        f"- Total Entities Masked: {session.get('total_masked', 0)}\n"
        f"- Total Entities Blocked: {session.get('total_blocked', 0)}\n\n"
        f"Sanitized Content Log:\n"
    )
    for c in contents:
        stream_content += f"[{c.get('content_type', 'text').upper()}]: {c.get('content', '')}\n"

    stream_len = len(stream_content)
    pdf_buffer.write(f"4 0 obj\n<< /Length {stream_len} >>\nstream\n{stream_content}\nendstream\nendobj\n".encode())
    pdf_buffer.write(b"xref\n0 5\n0000000000 65535 f\n0000000009 00000 n\n0000000058 00000 n\n0000000115 00000 n\n0000000212 00000 n\ntrailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n310\n%%EOF\n")

    pdf_buffer.seek(0)
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=memshield_session_{session_id}.pdf"},
    )
