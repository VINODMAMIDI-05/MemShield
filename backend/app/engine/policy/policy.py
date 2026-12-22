from typing import Dict, List, Optional

from app.schemas.enums import DataType, Destination, PolicyAction, PrivacyLevel

# Demonstration policy matrix (academic proof-of-concept rules only — NOT official banking regulations)
DESTINATION_POLICY_MATRIX: Dict[DataType, Dict[Destination, PolicyAction]] = {
    DataType.EMAIL: {
        Destination.BANK: PolicyAction.MASK,
        Destination.AI: PolicyAction.MASK,
        Destination.ANALYTICS: PolicyAction.ANONYMIZE,
    },
    DataType.PHONE: {
        Destination.BANK: PolicyAction.MASK,
        Destination.AI: PolicyAction.MASK,
        Destination.ANALYTICS: PolicyAction.ANONYMIZE,
    },
    DataType.ACCOUNT_NUMBER: {
        Destination.BANK: PolicyAction.TOKENIZE,
        Destination.AI: PolicyAction.MASK,
        Destination.ANALYTICS: PolicyAction.ANONYMIZE,
    },
    DataType.AMOUNT: {
        Destination.BANK: PolicyAction.ALLOW,
        Destination.AI: PolicyAction.ALLOW,
        Destination.ANALYTICS: PolicyAction.ANONYMIZE,
    },
    DataType.OTP: {
        Destination.BANK: PolicyAction.BLOCK,
        Destination.AI: PolicyAction.BLOCK,
        Destination.ANALYTICS: PolicyAction.BLOCK,
    },
    DataType.PIN: {
        Destination.BANK: PolicyAction.BLOCK,
        Destination.AI: PolicyAction.BLOCK,
        Destination.ANALYTICS: PolicyAction.BLOCK,
    },
    DataType.PASSWORD: {
        Destination.BANK: PolicyAction.BLOCK,
        Destination.AI: PolicyAction.BLOCK,
        Destination.ANALYTICS: PolicyAction.BLOCK,
    },
    DataType.GENERAL: {
        Destination.BANK: PolicyAction.ALLOW,
        Destination.AI: PolicyAction.ALLOW,
        Destination.ANALYTICS: PolicyAction.ALLOW,
    },
    # Extended compatibility mappings
    DataType.BANK_ACCOUNT: {
        Destination.BANK: PolicyAction.TOKENIZE,
        Destination.AI: PolicyAction.MASK,
        Destination.ANALYTICS: PolicyAction.ANONYMIZE,
    },
    DataType.CREDIT_CARD: {
        Destination.BANK: PolicyAction.TOKENIZE,
        Destination.AI: PolicyAction.MASK,
        Destination.ANALYTICS: PolicyAction.ANONYMIZE,
    },
    DataType.AADHAAR: {
        Destination.BANK: PolicyAction.MASK,
        Destination.AI: PolicyAction.MASK,
        Destination.ANALYTICS: PolicyAction.ANONYMIZE,
    },
    DataType.PAN: {
        Destination.BANK: PolicyAction.MASK,
        Destination.AI: PolicyAction.MASK,
        Destination.ANALYTICS: PolicyAction.ANONYMIZE,
    },
    DataType.API_KEY: {
        Destination.BANK: PolicyAction.BLOCK,
        Destination.AI: PolicyAction.BLOCK,
        Destination.ANALYTICS: PolicyAction.BLOCK,
    },
    DataType.AUTH_TOKEN: {
        Destination.BANK: PolicyAction.BLOCK,
        Destination.AI: PolicyAction.BLOCK,
        Destination.ANALYTICS: PolicyAction.BLOCK,
    },
    DataType.PRIVATE_KEY: {
        Destination.BANK: PolicyAction.BLOCK,
        Destination.AI: PolicyAction.BLOCK,
        Destination.ANALYTICS: PolicyAction.BLOCK,
    },
    DataType.ADDRESS: {
        Destination.BANK: PolicyAction.MASK,
        Destination.AI: PolicyAction.MASK,
        Destination.ANALYTICS: PolicyAction.ANONYMIZE,
    },
    DataType.PERSONAL_IDENTIFIER: {
        Destination.BANK: PolicyAction.PSEUDONYMIZE,
        Destination.AI: PolicyAction.MASK,
        Destination.ANALYTICS: PolicyAction.ANONYMIZE,
    },
}

# Core types displayed in the primary MemShield-UPI demonstration policy table
CORE_POLICY_ORDER: List[DataType] = [
    DataType.EMAIL,
    DataType.PHONE,
    DataType.ACCOUNT_NUMBER,
    DataType.AMOUNT,
    DataType.OTP,
    DataType.PIN,
    DataType.PASSWORD,
]


class PolicyEngine:
    # Legacy default policy retained for backward compatibility with raw-text pipeline
    DEFAULT_POLICY: Dict[DataType, PolicyAction] = {
        DataType.EMAIL: PolicyAction.MASK,
        DataType.PHONE: PolicyAction.MASK,
        DataType.AADHAAR: PolicyAction.BLOCK,
        DataType.PAN: PolicyAction.MASK,
        DataType.CREDIT_CARD: PolicyAction.BLOCK,
        DataType.BANK_ACCOUNT: PolicyAction.BLOCK,
        DataType.ACCOUNT_NUMBER: PolicyAction.BLOCK,
        DataType.AMOUNT: PolicyAction.ALLOW,
        DataType.OTP: PolicyAction.BLOCK,
        DataType.PIN: PolicyAction.BLOCK,
        DataType.PASSWORD: PolicyAction.BLOCK,
        DataType.API_KEY: PolicyAction.BLOCK,
        DataType.AUTH_TOKEN: PolicyAction.BLOCK,
        DataType.PRIVATE_KEY: PolicyAction.BLOCK,
        DataType.ADDRESS: PolicyAction.MASK,
        DataType.PERSONAL_IDENTIFIER: PolicyAction.MASK,
        DataType.GENERAL: PolicyAction.ALLOW,
    }

    @classmethod
    def validate_destination(cls, destination: str) -> Destination:
        """Validate and normalize destination. Raises ValueError for unknown destinations."""
        if not destination or not isinstance(destination, str):
            raise ValueError("Destination is required. Allowed: BANK, AI, ANALYTICS.")
        normalized = destination.strip().upper()
        try:
            return Destination(normalized)
        except ValueError:
            raise ValueError(
                f"Unknown destination '{destination}'. Allowed destinations: BANK, AI, ANALYTICS."
            )

    @classmethod
    def decide(
        cls,
        data_type: DataType,
        destination: Destination,
        custom_overrides: Optional[Dict[DataType, PolicyAction]] = None,
    ) -> PolicyAction:
        """Evaluate destination-aware protection action for a given data type."""
        if custom_overrides and data_type in custom_overrides:
            return custom_overrides[data_type]
        dest_map = DESTINATION_POLICY_MATRIX.get(data_type)
        if dest_map and destination in dest_map:
            return dest_map[destination]
        # Fail-safe default for unknown sensitive types
        return PolicyAction.MASK

    @classmethod
    def evaluate(
        cls,
        data_type: DataType,
        custom_policies: Optional[Dict[DataType, PolicyAction]] = None,
    ) -> PolicyAction:
        """Legacy evaluation retained for existing raw-text ProtectionPipeline."""
        if custom_policies and data_type in custom_policies:
            return custom_policies[data_type]
        return cls.DEFAULT_POLICY.get(data_type, PolicyAction.MASK)

    @classmethod
    def get_matrix_rows(cls) -> List[Dict[str, str]]:
        """Return the demonstration policy matrix rows for GET /api/v1/policies."""
        from app.engine.classifier.classifier import PrivacyClassifier

        rows: List[Dict[str, str]] = []
        for dt in CORE_POLICY_ORDER:
            lvl: PrivacyLevel = PrivacyClassifier.classify(dt)
            mapping = DESTINATION_POLICY_MATRIX[dt]
            rows.append(
                {
                    "data_type": dt.value,
                    "privacy_level": lvl.value,
                    "privacy_label": PrivacyClassifier.get_label(lvl),
                    "bank": mapping[Destination.BANK].value,
                    "ai": mapping[Destination.AI].value,
                    "analytics": mapping[Destination.ANALYTICS].value,
                }
            )
        return rows
