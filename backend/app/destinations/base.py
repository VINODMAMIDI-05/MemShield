from abc import ABC, abstractmethod
from typing import Any, Dict, List

from app.schemas.enums import Destination
from app.schemas.middleware import DestinationResponse


class BaseDestinationSimulator(ABC):
    """Base class for local academic destination simulators (NOT external integrations)."""

    destination: Destination
    display_name: str
    description: str

    @abstractmethod
    def receive(
        self,
        payload: Dict[str, Any],
        blocked_fields: List[str],
        fields_received: List[str],
        timestamp: str,
    ) -> DestinationResponse:
        pass
