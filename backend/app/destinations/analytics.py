from typing import Any, Dict, List

from app.destinations.base import BaseDestinationSimulator
from app.schemas.enums import Destination
from app.schemas.middleware import DestinationResponse


class AnalyticsSimulator(BaseDestinationSimulator):
    destination = Destination.ANALYTICS
    display_name = "Analytics Simulator"
    description = "Local simulated analytics pipeline. Receives anonymized metrics only (no personal/financial raw values or auth secrets)."

    def receive(
        self,
        payload: Dict[str, Any],
        blocked_fields: List[str],
        fields_received: List[str],
        timestamp: str,
    ) -> DestinationResponse:
        status = "PARTIAL_BLOCKED" if blocked_fields else "RECEIVED"
        confirmation = (
            f"Analytics Simulator (local PoC) ingested {len(fields_received)} anonymized/permitted field(s)"
            + (f" and excluded {len(blocked_fields)} blocked field(s)." if blocked_fields else ".")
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
