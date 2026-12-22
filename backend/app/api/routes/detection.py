from typing import Any, Dict, List
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from pydantic import BaseModel
from pymongo import DESCENDING
from pymongo.errors import PyMongoError

from app.api.deps import get_current_user
from app.db.mongodb import get_database, serialize_doc
from app.engine.classifier.classifier import PrivacyClassifier
from app.engine.detector.structured import StructuredDataDetector
from app.engine.pipeline import ProtectionPipeline
from app.engine.protection.protector import BLOCKED_PLACEHOLDER
from app.schemas.db_schemas import DetectionEventResponse
from app.schemas.enums import DataType, PrivacyLevel
from app.schemas.middleware import FieldDetectionResult, ScanRequest, ScanResponse

router = APIRouter()
pipeline = ProtectionPipeline()


class AnalyzeRequest(BaseModel):
    content: str


@router.post("/scan", response_model=ScanResponse)
async def scan_sensitive_data(req: ScanRequest):
    """
    Scan structured JSON (or plain text) for sensitive fields and classify PL1–PL4.
    Database-independent endpoint. Never returns raw OTP, PIN, or password values.
    """
    request_id = f"scan_{uuid.uuid4().hex[:10]}"
    ts = datetime.now(timezone.utc).isoformat()

    if isinstance(req.data, dict):
        detections = StructuredDataDetector.detect_json(req.data)
    else:
        detections = StructuredDataDetector.detect_json({"content": str(req.data)})

    results: List[FieldDetectionResult] = []
    has_critical = False
    for det in detections:
        level = PrivacyClassifier.classify(det.data_type)
        if level == PrivacyLevel.PL4:
            has_critical = True
            preview = BLOCKED_PLACEHOLDER
        elif det.data_type == DataType.GENERAL:
            preview = str(det.value)
        else:
            preview = "[SENSITIVE — CLASSIFIED]"

        results.append(
            FieldDetectionResult(
                field_name=det.field_name,
                data_type=det.data_type.value,
                privacy_level=level.value,
                privacy_label=PrivacyClassifier.get_label(level),
                confidence=det.confidence,
                detector=det.detector,
                preview=preview,
            )
        )

    sensitive_count = sum(1 for r in results if r.data_type != DataType.GENERAL.value)
    return ScanResponse(
        request_id=request_id,
        detected_fields=results,
        total_detected=sensitive_count,
        has_critical_fields=has_critical,
        timestamp=ts,
    )


@router.post("/analyze")
async def analyze_content(
    req: AnalyzeRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    # Legacy text-span analyzer retained for compatibility
    raw_detections = []
    for detector in pipeline.detectors:
        try:
            matches = detector.detect(req.content)
            raw_detections.extend(matches)
        except Exception:
            pass

    return {
        "detections": [
            {
                "type": r.type.value,
                "confidence": r.confidence,
                "start": r.start,
                "end": r.end,
            }
            for r in raw_detections
        ]
    }


@router.get("/types", response_model=List[str])
async def get_supported_types():
    return [t.value for t in DataType]


@router.get("/history", response_model=List[DetectionEventResponse])
async def get_detection_history(
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    try:
        cursor = db.detection_events.find({"user_id": current_user["id"]}).sort(
            "created_at", DESCENDING
        )
        docs = await cursor.to_list(length=500)
        return [serialize_doc(doc) for doc in docs if doc is not None]
    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve detection history.",
        )
