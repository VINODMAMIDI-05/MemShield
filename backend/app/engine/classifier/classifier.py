from typing import Dict, List

from app.schemas.enums import DataType, PrivacyLevel, SensitivityLevel

PRIVACY_LEVEL_METADATA: Dict[PrivacyLevel, Dict[str, object]] = {
    PrivacyLevel.PL1: {
        "level": "PL1",
        "name": "Low Sensitivity",
        "description": "General non-sensitive information that can normally be shared without heavy transformation.",
        "examples": ["Name", "Merchant note", "City", "Transaction purpose"],
    },
    PrivacyLevel.PL2: {
        "level": "PL2",
        "name": "Personal Information",
        "description": "Personally identifiable contact data that should be masked or anonymized depending on destination.",
        "examples": ["Email", "Phone"],
    },
    PrivacyLevel.PL3: {
        "level": "PL3",
        "name": "Financial/Sensitive Information",
        "description": "Financial and account-related attributes requiring tokenization, masking, anonymization, or strict scoping.",
        "examples": ["Account Number", "Amount"],
    },
    PrivacyLevel.PL4: {
        "level": "PL4",
        "name": "Critical Authentication Information",
        "description": "Authentication secrets that must never be forwarded to any downstream destination.",
        "examples": ["OTP", "PIN", "Password"],
    },
}


class EntityClassifier:
    @staticmethod
    def classify(data_type: DataType) -> SensitivityLevel:
        """
        Legacy sensitivity classification retained for existing pipeline compatibility.
        """
        confidential_types = {
            DataType.EMAIL,
            DataType.PHONE,
            DataType.ADDRESS,
            DataType.PAN,
            DataType.AADHAAR,
            DataType.PERSONAL_IDENTIFIER,
        }

        highly_confidential_types = {
            DataType.PASSWORD,
            DataType.PIN,
            DataType.OTP,
            DataType.API_KEY,
            DataType.AUTH_TOKEN,
            DataType.PRIVATE_KEY,
            DataType.CREDIT_CARD,
            DataType.BANK_ACCOUNT,
            DataType.ACCOUNT_NUMBER,
        }

        if data_type in highly_confidential_types:
            return SensitivityLevel.HIGHLY_CONFIDENTIAL
        elif data_type in confidential_types:
            return SensitivityLevel.CONFIDENTIAL
        elif data_type == DataType.AMOUNT:
            return SensitivityLevel.CONFIDENTIAL
        elif data_type == DataType.GENERAL:
            return SensitivityLevel.PUBLIC
        else:
            return SensitivityLevel.INTERNAL


class PrivacyClassifier:
    """
    MemShield-UPI Privacy Classification Engine (PL1 - PL4).
    Database-independent service.
    """

    _MAP: Dict[DataType, PrivacyLevel] = {
        DataType.GENERAL: PrivacyLevel.PL1,
        DataType.EMAIL: PrivacyLevel.PL2,
        DataType.PHONE: PrivacyLevel.PL2,
        DataType.ADDRESS: PrivacyLevel.PL2,
        DataType.PERSONAL_IDENTIFIER: PrivacyLevel.PL2,
        DataType.ACCOUNT_NUMBER: PrivacyLevel.PL3,
        DataType.BANK_ACCOUNT: PrivacyLevel.PL3,
        DataType.AMOUNT: PrivacyLevel.PL3,
        DataType.CREDIT_CARD: PrivacyLevel.PL3,
        DataType.PAN: PrivacyLevel.PL3,
        DataType.AADHAAR: PrivacyLevel.PL3,
        DataType.OTP: PrivacyLevel.PL4,
        DataType.PIN: PrivacyLevel.PL4,
        DataType.PASSWORD: PrivacyLevel.PL4,
        DataType.API_KEY: PrivacyLevel.PL4,
        DataType.AUTH_TOKEN: PrivacyLevel.PL4,
        DataType.PRIVATE_KEY: PrivacyLevel.PL4,
    }

    @classmethod
    def classify(cls, data_type: DataType) -> PrivacyLevel:
        return cls._MAP.get(data_type, PrivacyLevel.PL1)

    @classmethod
    def get_label(cls, level: PrivacyLevel) -> str:
        meta = PRIVACY_LEVEL_METADATA.get(level)
        return str(meta["name"]) if meta else "Unknown"

    @classmethod
    def get_all_levels(cls) -> List[Dict[str, object]]:
        return [PRIVACY_LEVEL_METADATA[lvl] for lvl in [PrivacyLevel.PL1, PrivacyLevel.PL2, PrivacyLevel.PL3, PrivacyLevel.PL4]]
