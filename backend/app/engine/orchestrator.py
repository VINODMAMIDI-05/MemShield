import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List

from app.destinations.router import DestinationRouter
from app.engine.classifier.classifier import PrivacyClassifier
from app.engine.detector.structured import StructuredDataDetector
from app.engine.policy.policy import PolicyEngine
from app.engine.protection.protector import BLOCKED_PLACEHOLDER, DataProtector
from app.repositories.interfaces import (
    AuditRepository,
    DestinationLogRepository,
    RequestRepository,
)
from app.schemas.enums import DataType, Destination, PolicyAction, PrivacyLevel
from app.schemas.middleware import (
    AuditRecord,
    FieldDetectionResult,
    MiddlewareProcessResponse,
    WorkflowStage,
)


def _set_nested(target: Dict[str, Any], path: str, value: Any) -> None:
    """Reconstruct nested dictionary keys from simple dot paths (handles list indices safely)."""
    parts = path.split(".")
    curr: Any = target
    for i, part in enumerate(parts):
        is_last = i == len(parts) - 1
        if "[" in part and part.endswith("]"):
            key, idx_str = part[:-1].split("[", 1)
            idx = int(idx_str)
            if key not in curr or not isinstance(curr[key], list):
                curr[key] = []
            while len(curr[key]) <= idx:
                curr[key].append({})
            if is_last:
                curr[key][idx] = value
            else:
                if not isinstance(curr[key][idx], dict):
                    curr[key][idx] = {}
                curr = curr[key][idx]
        else:
            if is_last:
                curr[part] = value
            else:
                if part not in curr or not isinstance(curr[part], dict):
                    curr[part] = {}
                curr = curr[part]


class MiddlewareOrchestrator:
    """
    Executes the complete MemShield-UPI workflow:
    INPUT → DETECT → CLASSIFY → DECIDE → PROTECT → ROUTE → AUDIT

    Database-agnostic: persists metadata via injected Repository interfaces.
    """

    def __init__(
        self,
        audit_repo: AuditRepository,
        request_repo: RequestRepository,
        destination_log_repo: DestinationLogRepository,
        persistence_mode: str = "IN_MEMORY_TEMP",
    ) -> None:
        self.audit_repo = audit_repo
        self.request_repo = request_repo
        self.destination_log_repo = destination_log_repo
        self.persistence_mode = persistence_mode

    async def process(
        self,
        data: Dict[str, Any],
        destination_raw: str,
    ) -> MiddlewareProcessResponse:
        # 1. INPUT & DESTINATION VALIDATION (rejects unknown destinations)
        destination: Destination = PolicyEngine.validate_destination(destination_raw)
        request_id = f"req_{uuid.uuid4().hex[:10]}"
        ts = datetime.now(timezone.utc).isoformat()

        # 2. DETECT sensitive fields in structured/nested JSON
        raw_detections = StructuredDataDetector.detect_json(data)

        protector = DataProtector()
        detected_results: List[FieldDetectionResult] = []
        privacy_levels: Dict[str, str] = {}
        protection_actions: Dict[str, str] = {}
        protected_output: Dict[str, Any] = {}
        permitted_payload: Dict[str, Any] = {}
        fields_received: List[str] = []
        blocked_fields: List[str] = []
        audit_entries: List[AuditRecord] = []

        sensitive_count = 0
        protected_count = 0

        for det in raw_detections:
            # 3. CLASSIFY privacy level (PL1 - PL4)
            level: PrivacyLevel = PrivacyClassifier.classify(det.data_type)
            privacy_levels[det.field_name] = level.value

            if det.data_type != DataType.GENERAL:
                sensitive_count += 1

            # 4. DECIDE destination-aware policy action
            action: PolicyAction = PolicyEngine.decide(det.data_type, destination)
            protection_actions[det.field_name] = action.value

            # 5. PROTECT field value
            protected_val = protector.protect(det.value, det.data_type, action)

            if action == PolicyAction.BLOCK:
                blocked_fields.append(det.field_name)
                # Visible marker in middleware output ONLY; field is NOT sent to destination!
                _set_nested(protected_output, det.field_name, BLOCKED_PLACEHOLDER)
                routing_status = "BLOCKED_NOT_SENT"
                preview = BLOCKED_PLACEHOLDER
            else:
                if action != PolicyAction.ALLOW:
                    protected_count += 1
                _set_nested(protected_output, det.field_name, protected_val)
                _set_nested(permitted_payload, det.field_name, protected_val)
                fields_received.append(det.field_name)
                routing_status = "FORWARDED"
                # Safe preview: never return raw OTP/PIN/PASSWORD
                preview = (
                    str(protected_val)
                    if level != PrivacyLevel.PL4
                    else BLOCKED_PLACEHOLDER
                )

            detected_results.append(
                FieldDetectionResult(
                    field_name=det.field_name,
                    data_type=det.data_type.value,
                    privacy_level=level.value,
                    privacy_label=PrivacyClassifier.get_label(level),
                    confidence=det.confidence,
                    detector=det.detector,
                    preview=preview,
                    action=action.value,
                    routing_status=routing_status,
                )
            )

            # Prepare sanitized audit record (ZERO raw values stored!)
            audit_entries.append(
                AuditRecord(
                    id=f"aud_{uuid.uuid4().hex[:8]}",
                    request_id=request_id,
                    field_name=det.field_name,
                    data_type=det.data_type.value,
                    privacy_level=level.value,
                    destination=destination.value,
                    protection_action=action.value,
                    status=routing_status,
                    persistence_mode=self.persistence_mode,
                    timestamp=ts,
                )
            )

        # 6. ROUTE permitted protected payload ONLY to local destination simulator
        destination_response = DestinationRouter.route(
            destination=destination,
            permitted_payload=permitted_payload,
            blocked_fields=blocked_fields,
            fields_received=fields_received,
            timestamp=ts,
        )

        # 7. AUDIT & PERSIST via repository interfaces (temporary in-memory until Dev 1 wires MongoDB)
        await self.audit_repo.save_many([a.model_dump() for a in audit_entries])
        await self.request_repo.save_request(
            {
                "request_id": request_id,
                "destination": destination.value,
                "processing_status": destination_response.status,
                "sensitive_detected": sensitive_count,
                "protected_fields": protected_count,
                "blocked_fields": len(blocked_fields),
                "fields_received": len(fields_received),
                "timestamp": ts,
            }
        )
        await self.destination_log_repo.save_delivery(
            {
                "request_id": request_id,
                "destination": destination.value,
                "status": destination_response.status,
                "confirmation": destination_response.confirmation,
                "fields_received": fields_received,
                "blocked_fields": blocked_fields,
                "payload": permitted_payload,
                "timestamp": ts,
            }
        )

        audit_status = (
            "RECORDED_IN_MEMORY_TEMP"
            if self.persistence_mode == "IN_MEMORY_TEMP"
            else "PERSISTED"
        )

        workflow = [
            WorkflowStage(
                stage="INPUT",
                status="COMPLETED",
                summary=f"Received {len(raw_detections)} field(s) targeting {destination.value}.",
            ),
            WorkflowStage(
                stage="DETECT",
                status="COMPLETED",
                summary=f"Detected {sensitive_count} sensitive field(s) across {len(raw_detections)} total field(s).",
            ),
            WorkflowStage(
                stage="CLASSIFY",
                status="COMPLETED",
                summary="Assigned PL1–PL4 privacy levels to every field.",
            ),
            WorkflowStage(
                stage="DECIDE",
                status="COMPLETED",
                summary=f"Evaluated {destination.value} destination-aware demonstration policy matrix.",
            ),
            WorkflowStage(
                stage="PROTECT",
                status="COMPLETED",
                summary=f"Transformed {protected_count} field(s); blocked {len(blocked_fields)} field(s).",
            ),
            WorkflowStage(
                stage="ROUTE",
                status=destination_response.status,
                summary=destination_response.confirmation,
            ),
            WorkflowStage(
                stage="AUDIT",
                status=audit_status,
                summary=f"Logged {len(audit_entries)} sanitized metadata record(s) without raw secrets ({self.persistence_mode}).",
            ),
        ]

        return MiddlewareProcessResponse(
            request_id=request_id,
            destination=destination.value,
            workflow=workflow,
            detected_fields=detected_results,
            privacy_levels=privacy_levels,
            protection_actions=protection_actions,
            protected_output=protected_output,
            destination_response=destination_response,
            blocked_fields=blocked_fields,
            audit_status=audit_status,
            persistence_mode=self.persistence_mode,
            audit_entries=audit_entries,
            timestamp=ts,
        )
