from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import DESCENDING
from pymongo.errors import PyMongoError

from app.api.deps import get_current_user
from app.db.mongodb import get_database, serialize_doc, utc_now
from app.engine.classifier.classifier import PrivacyClassifier
from app.engine.policy.policy import PolicyEngine
from app.models.documents import PolicyRuleDocument
from app.schemas.db_schemas import PolicyCreate, PolicyResponse, PolicyUpdate

router = APIRouter()


@router.get("")
async def get_destination_policy_matrix() -> Dict[str, Any]:
    """
    Return the authoritative backend destination-aware demonstration policy matrix
    and PL1–PL4 privacy classification definitions.
    Database-independent endpoint.
    """
    return {
        "disclaimer": (
            "These are academic demonstration rules for MemShield-UPI, "
            "not official banking, NPCI, or regulatory requirements."
        ),
        "destinations": ["BANK", "AI", "ANALYTICS"],
        "privacy_levels": PrivacyClassifier.get_all_levels(),
        "matrix": PolicyEngine.get_matrix_rows(),
    }


@router.get("/custom", response_model=List[PolicyResponse])
async def list_custom_policies(
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    try:
        cursor = db.policy_rules.find({"owner_id": current_user["id"]}).sort("created_at", DESCENDING)
        docs = await cursor.to_list(length=500)
        return [serialize_doc(doc) for doc in docs if doc is not None]
    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve policies.",
        )


@router.post("", response_model=PolicyResponse, status_code=status.HTTP_201_CREATED)
async def create_policy(
    policy_in: PolicyCreate,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    now = utc_now()
    policy_doc = PolicyRuleDocument(
        owner_id=current_user["id"],
        scope=policy_in.scope,
        data_type=policy_in.data_type,
        sensitivity=policy_in.sensitivity,
        privacy_level=policy_in.privacy_level,
        destination=policy_in.destination,
        action=policy_in.action,
        enabled=policy_in.enabled,
        created_at=now,
        updated_at=now,
    ).model_dump()

    try:
        await db.policy_rules.insert_one(policy_doc)
    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create policy.",
        )
    return serialize_doc(policy_doc)


@router.get("/{id}", response_model=PolicyResponse)
async def get_policy(
    id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    policy = await db.policy_rules.find_one({"id": id, "owner_id": current_user["id"]})
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    return serialize_doc(policy)


@router.put("/{id}", response_model=PolicyResponse)
async def update_policy(
    id: str,
    policy_in: PolicyUpdate,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    updates = policy_in.model_dump(exclude_unset=True)
    if not updates:
        existing = await db.policy_rules.find_one({"id": id, "owner_id": current_user["id"]})
        if not existing:
            raise HTTPException(status_code=404, detail="Policy not found")
        return serialize_doc(existing)

    updates["updated_at"] = utc_now()
    try:
        result = await db.policy_rules.update_one(
            {"id": id, "owner_id": current_user["id"]},
            {"$set": updates},
        )
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Policy not found")
        updated = await db.policy_rules.find_one({"id": id, "owner_id": current_user["id"]})
    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update policy.",
        )
    return serialize_doc(updated)


@router.delete("/{id}")
async def delete_policy(
    id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    try:
        result = await db.policy_rules.delete_one({"id": id, "owner_id": current_user["id"]})
    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete policy.",
        )
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Policy not found")
    return {"message": "Policy deleted successfully"}
