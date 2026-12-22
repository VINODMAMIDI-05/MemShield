from enum import Enum


class SensitivityLevel(str, Enum):
    PUBLIC = "PUBLIC"
    INTERNAL = "INTERNAL"
    CONFIDENTIAL = "CONFIDENTIAL"
    HIGHLY_CONFIDENTIAL = "HIGHLY_CONFIDENTIAL"


class PrivacyLevel(str, Enum):
    PL1 = "PL1"  # Low Sensitivity
    PL2 = "PL2"  # Personal Information
    PL3 = "PL3"  # Financial/Sensitive Information
    PL4 = "PL4"  # Critical Authentication Information


class Destination(str, Enum):
    BANK = "BANK"
    AI = "AI"
    ANALYTICS = "ANALYTICS"


class DataType(str, Enum):
    # MemShield-UPI core data types
    GENERAL = "GENERAL"
    EMAIL = "EMAIL"
    PHONE = "PHONE"
    ACCOUNT_NUMBER = "ACCOUNT_NUMBER"
    AMOUNT = "AMOUNT"
    OTP = "OTP"
    PIN = "PIN"
    PASSWORD = "PASSWORD"

    # Legacy / extended types retained for backward compatibility
    AADHAAR = "AADHAAR"
    PAN = "PAN"
    CREDIT_CARD = "CREDIT_CARD"
    BANK_ACCOUNT = "BANK_ACCOUNT"
    API_KEY = "API_KEY"
    AUTH_TOKEN = "AUTH_TOKEN"
    PRIVATE_KEY = "PRIVATE_KEY"
    ADDRESS = "ADDRESS"
    PERSONAL_IDENTIFIER = "PERSONAL_IDENTIFIER"


class PolicyAction(str, Enum):
    ALLOW = "ALLOW"
    MASK = "MASK"
    TOKENIZE = "TOKENIZE"
    ANONYMIZE = "ANONYMIZE"
    PSEUDONYMIZE = "PSEUDONYMIZE"
    BLOCK = "BLOCK"
