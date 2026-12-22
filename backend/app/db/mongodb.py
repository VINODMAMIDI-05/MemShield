import hashlib
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import uuid

from fastapi import HTTPException, status
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import ASCENDING, DESCENDING
from pymongo.errors import PyMongoError

from app.core.config import settings

logger = logging.getLogger("memshield.mongodb")

mongo_client: Optional[AsyncIOMotorClient] = None
mongo_db: Optional[AsyncIOMotorDatabase] = None


def utc_now() -> datetime:
    """Return a timezone-aware UTC datetime."""
    return datetime.now(timezone.utc)


def serialize_doc(doc: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Strip internal MongoDB _id and convert any remaining ObjectIds to strings."""
    if doc is None:
        return None
    clean = dict(doc)
    raw_id = clean.pop("_id", None)
    if "id" not in clean and raw_id is not None:
        clean["id"] = str(raw_id)
    return clean


async def create_indexes(db: AsyncIOMotorDatabase) -> None:
    """Create indexes for all MemShield-UPI collections."""
    # users
    await db.users.create_index([("id", ASCENDING)], unique=True)
    await db.users.create_index([("email", ASCENDING)], unique=True)

    # settings
    await db.settings.create_index([("user_id", ASCENDING)], unique=True)

    # sessions
    await db.sessions.create_index([("id", ASCENDING)], unique=True)
    await db.sessions.create_index([("user_id", ASCENDING), ("started_at", DESCENDING)])
    await db.sessions.create_index([("user_id", ASCENDING), ("status", ASCENDING)])

    # policy_rules
    await db.policy_rules.create_index([("id", ASCENDING)], unique=True)
    await db.policy_rules.create_index([("owner_id", ASCENDING)])
    await db.policy_rules.create_index(
        [("owner_id", ASCENDING), ("data_type", ASCENDING), ("destination", ASCENDING)]
    )

    # detection_events
    await db.detection_events.create_index([("id", ASCENDING)], unique=True)
    await db.detection_events.create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
    await db.detection_events.create_index([("session_id", ASCENDING), ("created_at", DESCENDING)])
    await db.detection_events.create_index([("request_id", ASCENDING)])

    # requests
    await db.requests.create_index([("request_id", ASCENDING)], unique=True)
    await db.requests.create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
    await db.requests.create_index([("session_id", ASCENDING)])
    await db.requests.create_index([("destination", ASCENDING)])

    # audit_logs
    await db.audit_logs.create_index([("id", ASCENDING)], unique=True)
    await db.audit_logs.create_index([("user_id", ASCENDING), ("timestamp", DESCENDING)])
    await db.audit_logs.create_index([("session_id", ASCENDING), ("timestamp", DESCENDING)])
    await db.audit_logs.create_index([("request_id", ASCENDING)])
    await db.audit_logs.create_index([("event_type", ASCENDING)])
    await db.audit_logs.create_index([("destination", ASCENDING)])

    # sanitized_contents (preserved for transcript/summary/pdf routes)
    await db.sanitized_contents.create_index([("id", ASCENDING)], unique=True)
    await db.sanitized_contents.create_index([("session_id", ASCENDING), ("created_at", ASCENDING)])
    await db.sanitized_contents.create_index([("user_id", ASCENDING)])

    # ai_memory (preserved for AI memory endpoint with user isolation)
    await db.ai_memory.create_index([("user_id", ASCENDING), ("timestamp", DESCENDING)])
    await db.ai_memory.create_index([("session_id", ASCENDING), ("timestamp", DESCENDING)])


async def connect_to_mongo() -> bool:
    """
    Initialize the MongoDB connection pool, verify connectivity with ping,
    and ensure indexes exist. Never falls back to SQLite or in-memory storage.
    """
    global mongo_client, mongo_db

    if not settings.MONGODB_URI:
        mongo_client = None
        mongo_db = None
        logger.error("MONGODB_URI is not configured. Database will report unhealthy.")
        return False

    try:
        logger.info("Connecting to MongoDB database '%s'...", settings.MONGODB_DB_NAME)
        client = AsyncIOMotorClient(
            settings.MONGODB_URI,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=5000,
            tz_aware=True,
        )
        await client.admin.command("ping")
        db = client[settings.MONGODB_DB_NAME]
        await create_indexes(db)

        mongo_client = client
        mongo_db = db
        logger.info("Connected to MongoDB database '%s'.", settings.MONGODB_DB_NAME)
        return True
    except PyMongoError as exc:
        logger.error("MongoDB connection failed (%s). Database will report unhealthy.", type(exc).__name__)
        mongo_client = None
        mongo_db = None
        return False
    except Exception as exc:
        logger.error("Unexpected MongoDB startup error (%s). Database will report unhealthy.", type(exc).__name__)
        mongo_client = None
        mongo_db = None
        return False


async def close_mongo_connection() -> None:
    """Close MongoDB connection pool cleanly on application shutdown."""
    global mongo_client, mongo_db
    if mongo_client is not None:
        mongo_client.close()
        logger.info("MongoDB connection closed.")
    mongo_client = None
    mongo_db = None


def get_mongo_db_instance() -> Optional[AsyncIOMotorDatabase]:
    """Return the current MongoDB database handle (or None if disconnected)."""
    return mongo_db


async def ping_mongo() -> bool:
    """Actively ping MongoDB to report accurate runtime health."""
    if mongo_client is None or mongo_db is None:
        return False
    try:
        await mongo_client.admin.command("ping")
        return True
    except Exception:
        return False


async def get_database() -> AsyncIOMotorDatabase:
    """
    FastAPI dependency providing the active MongoDB database instance.
    Fails explicitly with HTTP 503 when MongoDB is unavailable.
    """
    if mongo_db is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database unavailable: MongoDB is not connected.",
        )
    return mongo_db


def compute_audit_hash(
    event_type: str,
    action: str,
    data_type: Optional[str],
    privacy_level: Optional[str],
    destination: Optional[str],
    request_id: Optional[str],
    session_id: Optional[str],
    user_id: Optional[str],
    processing_status: Optional[str],
    timestamp_iso: str,
) -> str:
    """Compute a SHA-256 tamper-evidence hash over audit metadata fields."""
    payload = "|".join(
        str(part or "")
        for part in [
            event_type,
            action,
            data_type,
            privacy_level,
            destination,
            request_id,
            session_id,
            user_id,
            processing_status,
            timestamp_iso,
        ]
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


async def save_audit_log(
    db: AsyncIOMotorDatabase,
    *,
    user_id: str,
    event_type: str,
    action: str,
    session_id: Optional[str] = None,
    request_id: Optional[str] = None,
    field_name: Optional[str] = None,
    data_type: Optional[str] = None,
    privacy_level: Optional[str] = None,
    destination: Optional[str] = None,
    processing_status: str = "PROCESSED",
    risk_level: str = "MEDIUM",
    metadata: Optional[Dict[str, Any]] = None,
    ip_address: Optional[str] = None,
) -> str:
    """
    Persist an audit log record into MongoDB `audit_logs`.
    Callers MUST NOT pass raw OTPs, PINs, passwords, or sensitive values.
    Raises PyMongoError if insertion fails so callers never fake success.
    """
    ts = utc_now()
    ts_iso = ts.isoformat()
    log_id = str(uuid.uuid4())
    sha256_hash = compute_audit_hash(
        event_type=event_type,
        action=action,
        data_type=data_type,
        privacy_level=privacy_level,
        destination=destination,
        request_id=request_id,
        session_id=session_id,
        user_id=user_id,
        processing_status=processing_status,
        timestamp_iso=ts_iso,
    )

    doc = {
        "id": log_id,
        "user_id": user_id,
        "session_id": session_id,
        "request_id": request_id,
        "field_name": field_name,
        "event_type": event_type,
        "action": action,
        "data_type": data_type,
        "privacy_level": privacy_level,
        "destination": destination,
        "processing_status": processing_status,
        "risk_level": risk_level,
        "metadata": metadata or {},
        "ip_address": ip_address,
        "sha256_hash": sha256_hash,
        "timestamp": ts,
    }
    await db.audit_logs.insert_one(doc)
    return log_id


async def save_mongo_ai_memory(
    db: AsyncIOMotorDatabase,
    *,
    user_id: str,
    session_id: str,
    safe_content: str,
    detections_count: int,
    memory_status: str = "SANITIZED_CONTEXT",
    vector_indexed: bool = True,
    metadata: Optional[Dict[str, Any]] = None,
) -> str:
    """Persist sanitized AI memory context in MongoDB `ai_memory` scoped to a user."""
    memory_id = str(uuid.uuid4())
    doc = {
        "id": memory_id,
        "user_id": user_id,
        "session_id": session_id,
        "safe_content": safe_content,
        "detections_count": detections_count,
        "memory_status": memory_status,
        "vector_indexed": vector_indexed,
        "metadata": metadata or {},
        "timestamp": utc_now(),
    }
    await db.ai_memory.insert_one(doc)
    return memory_id


async def get_mongo_audit_logs(
    db: AsyncIOMotorDatabase,
    *,
    user_id: str,
    limit: int = 50,
    session_id: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Query recent audit logs for a specific user from MongoDB."""
    query: Dict[str, Any] = {"user_id": user_id}
    if session_id:
        query["session_id"] = session_id

    cursor = db.audit_logs.find(query).sort("timestamp", DESCENDING).limit(limit)
    docs = await cursor.to_list(length=limit)
    return [serialize_doc(d) for d in docs if d is not None]


async def get_mongo_ai_memories(
    db: AsyncIOMotorDatabase,
    *,
    user_id: str,
    limit: int = 50,
    session_id: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Query sanitized AI memory records for a specific user from MongoDB."""
    query: Dict[str, Any] = {"user_id": user_id}
    if session_id:
        query["session_id"] = session_id

    cursor = db.ai_memory.find(query).sort("timestamp", DESCENDING).limit(limit)
    docs = await cursor.to_list(length=limit)
    return [serialize_doc(d) for d in docs if d is not None]
