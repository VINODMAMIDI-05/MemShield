from typing import Any, Dict, List

from app.destinations.ai import AISimulator
from app.destinations.analytics import AnalyticsSimulator
from app.destinations.bank import BankSimulator
from app.destinations.base import BaseDestinationSimulator
from app.schemas.enums import Destination
from app.schemas.middleware import DestinationResponse


class DestinationRouter:
    """Routes protected payloads strictly to local academic destination simulators."""

    _SIMULATORS: Dict[Destination, BaseDestinationSimulator] = {
        Destination.BANK: BankSimulator(),
        Destination.AI: AISimulator(),
        Destination.ANALYTICS: AnalyticsSimulator(),
    }

    @classmethod
    def route(
        cls,
        destination: Destination,
        permitted_payload: Dict[str, Any],
        blocked_fields: List[str],
        fields_received: List[str],
        timestamp: str,
    ) -> DestinationResponse:
        simulator = cls._SIMULATORS.get(destination)
        if simulator is None:
            raise ValueError(f"Unsupported destination: {destination}")
        return simulator.receive(
            payload=permitted_payload,
            blocked_fields=blocked_fields,
            fields_received=fields_received,
            timestamp=timestamp,
        )

    @classmethod
    def list_destinations(cls) -> List[Dict[str, str]]:
        return [
            {
                "id": sim.destination.value,
                "name": sim.display_name,
                "description": sim.description,
                "mode": "LOCAL_ACADEMIC_SIMULATOR",
            }
            for sim in cls._SIMULATORS.values()
        ]
