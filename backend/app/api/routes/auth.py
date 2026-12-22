from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from pydantic import ValidationError
from pymongo.errors import DuplicateKeyError, PyMongoError

from app.api.deps import get_current_user
from app.core.security import create_access_token, get_password_hash, verify_password
from app.db.mongodb import get_database, serialize_doc, utc_now
from app.models.documents import SettingDocument, UserDocument
from app.schemas.db_schemas import Token, UserCreate, UserLogin, UserResponse

router = APIRouter()


def _public_user(doc: Dict[str, Any]) -> Dict[str, Any]:
    clean = serialize_doc(doc) or {}
    clean.pop("password_hash", None)
    return clean


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register(
    user_in: UserCreate,
    db: AsyncIOMotorDatabase = Depends(get_database),
):
    email_normalized = str(user_in.email).strip().lower()
    existing = await db.users.find_one({"email": email_normalized})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    now = utc_now()
    user_doc = UserDocument(
        name=user_in.name.strip(),
        email=email_normalized,
        password_hash=get_password_hash(user_in.password),
        role="USER",
        created_at=now,
        updated_at=now,
    ).model_dump()

    settings_doc = SettingDocument(
        user_id=user_doc["id"],
        protection_enabled=True,
        detection_mode="standard",
        processing_mode="realtime",
        notification_enabled=True,
        created_at=now,
        updated_at=now,
    ).model_dump()

    try:
        await db.users.insert_one(user_doc)
        await db.settings.insert_one(settings_doc)
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to persist user account.",
        )

    access_token = create_access_token(subject=user_doc["id"])
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": _public_user(user_doc),
    }


@router.post("/login", response_model=Token)
async def login(
    request: Request,
    db: AsyncIOMotorDatabase = Depends(get_database),
):
    content_type = request.headers.get("content-type", "").lower()
    email = None
    password = None

    if "application/x-www-form-urlencoded" in content_type or "multipart/form-data" in content_type:
        form = await request.form()
        email = form.get("username") or form.get("email")
        password = form.get("password")
    else:
        try:
            body = await request.json()
            parsed = UserLogin.model_validate(body)
            email = str(parsed.email)
            password = parsed.password
        except (ValueError, ValidationError):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Valid email and password required",
            )

    if not email or not password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username/email and password required",
        )

    email_normalized = str(email).strip().lower()
    try:
        user = await db.users.find_one({"email": email_normalized})
    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error during authentication.",
        )

    if not user or not verify_password(str(password), user.get("password_hash", "")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    now = utc_now()
    try:
        await db.users.update_one(
            {"id": user["id"]},
            {"$set": {"last_login": now, "updated_at": now}},
        )
        user["last_login"] = now
    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update login timestamp.",
        )

    access_token = create_access_token(subject=user["id"])
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": _public_user(user),
    }


@router.get("/me", response_model=UserResponse)
async def read_current_user(current_user: Dict[str, Any] = Depends(get_current_user)):
    return _public_user(current_user)


@router.post("/logout")
async def logout():
    return {"message": "Successfully logged out"}
