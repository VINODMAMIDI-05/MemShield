from typing import Any, Dict, List

from app.destinations.base import BaseDestinationSimulator
from app.schemas.enums import Destination
from app.schemas.middleware import DestinationResponse


class BankSimulator(BaseDestinationSimulator):
    destination = Destination.BANK
    display_name = "Bank Simulator"
    description = "Local simulated banking endpoint. Receives permitted tokenized/masked financial fields only (never OTP/PIN/Password)."

    def receive(
        self,
        payload: Dict[str, Any],
        blocked_fields: List[str],
        fields_received: List[str],
        timestamp: str,
    ) -> DestinationResponse:
        status = "PARTIAL_BLOCKED" if blocked_fields else "RECEIVED"
        confirmation = (
            f"Bank Simulator (local PoC) accepted {len(fields_received)} permitted field(s)"
            + (f" and confirmed {len(blocked_fields)} blocked field(s) were NOT sent." if blocked_fields else ".")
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
