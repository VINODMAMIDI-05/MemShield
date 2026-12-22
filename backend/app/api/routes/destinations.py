from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, Query

from app.destinations.router import DestinationRouter
from app.repositories.interfaces import DestinationLogRepository
from app.repositories.provider import (
    get_destination_log_repository,
    get_persistence_mode,
)

router = APIRouter()


@router.get("")
async def list_destinations(
    destination: Optional[str] = Query(default=None),
    limit: int = Query(default=20, le=100),
    repo: DestinationLogRepository = Depends(get_destination_log_repository),
) -> Dict[str, Any]:
    """
    Return metadata and recent permitted protected payloads delivered to each
    local academic destination simulator (Bank, AI, Analytics).
    """
    simulators = DestinationRouter.list_destinations()
    deliveries_by_dest: Dict[str, List[Dict[str, Any]]] = {}

    if destination:
        dest_u = destination.strip().upper()
        deliveries_by_dest[dest_u] = await repo.list_deliveries(
            destination=dest_u, limit=limit
        )
    else:
        for sim in simulators:
            sim_id = sim["id"]
            deliveries_by_dest[sim_id] = await repo.list_deliveries(
                destination=sim_id, limit=limit
            )

    return {
        "destinations": simulators,
        "deliveries": deliveries_by_dest,
        "persistence_mode": get_persistence_mode(),
        "note": "Local academic simulators only — no real bank, NPCI, or external AI network calls.",
    }
