from typing import Any, Dict

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.api.deps import get_current_user

router = APIRouter()


@router.post("/transcribe")
async def transcribe_audio(
    file: UploadFile = File(...),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    if not file.filename or not file.filename.lower().endswith((".mp3", ".wav", ".m4a", ".webm")):
        raise HTTPException(status_code=400, detail="Invalid audio format")

    # Return a mock transcription containing sensitive entities for pipeline testing
    return {
        "filename": file.filename,
        "transcript": "Meeting transcript: Speaker A stated that my password is BlueTiger123 and my email is john@example.com.",
    }
