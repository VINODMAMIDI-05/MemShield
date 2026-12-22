from typing import Any, Dict, List

from app.destinations.base import BaseDestinationSimulator
from app.schemas.enums import Destination
from app.schemas.middleware import DestinationResponse


class AISimulator(BaseDestinationSimulator):
    destination = Destination.AI
    display_name = "AI Simulator"
    description = "Local simulated AI assistant endpoint. Receives masked/permitted context only (never raw credentials or OTP/PIN/Password)."

    def receive(
        self,
        payload: Dict[str, Any],
        blocked_fields: List[str],
        fields_received: List[str],
        timestamp: str,
    ) -> DestinationResponse:
        status = "PARTIAL_BLOCKED" if blocked_fields else "RECEIVED"
        confirmation = (
            f"AI Simulator (local PoC) processed {len(fields_received)} permitted field(s) safely"
            + (f"; {len(blocked_fields)} restricted field(s) were blocked upstream." if blocked_fields else ".")
        )
        return DestinationResponse(
            destination=self.destination.value,
            status=status,
            confirmation=confirmation,
            fields_received=fields_received,
            blocked_fields=blocked_fields,
            payload=payload,
            timestamp=timestamp,
        )
