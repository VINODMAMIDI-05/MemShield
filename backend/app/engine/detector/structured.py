import re
from dataclasses import dataclass
from typing import Any, Dict, List, Tuple

from app.schemas.enums import DataType


@dataclass
class StructuredDetection:
    field_name: str
    value: Any
    data_type: DataType
    confidence: float
    detector: str  # FieldRuleDetector | RegexValueDetector | DefaultRule


class StructuredDataDetector:
    """
    Detects sensitive data in structured (including nested) JSON payloads.
    Uses field-name rules first, followed by carefully disambiguated regex rules.
    Never logs raw OTP, PIN, or password values.
    """

    # Compiled value regexes
    _EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
    # Indian/international 10-digit phone (optionally prefixed with +91 / country code)
    _PHONE_RE = re.compile(
        r"^(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}|\d{5}[-.\s]?\d{5}|[6-9]\d{9})$"
    )
    # Standalone bank account number: 11-18 digits (avoids confusing with 10-digit phone)
    _ACCOUNT_RE = re.compile(r"^\d{11,18}$")
    # Currency / amount patterns (e.g., "₹5000", "Rs. 2500.50", "INR 1000", "$45.00")
    _CURRENCY_RE = re.compile(r"^(?:₹|rs\.?|inr|\$)\s*\d[\d,]*(?:\.\d{1,2})?$", re.IGNORECASE)
    _NUMERIC_RE = re.compile(r"^\d+(?:\.\d{1,2})?$")
    _OTP_TEXT_RE = re.compile(r"\b(?:otp|one[-_ ]?time[-_ ]?password|verification[-_ ]?code)\b", re.IGNORECASE)
    _PIN_TEXT_RE = re.compile(r"\b(?:upi[-_ ]?pin|atm[-_ ]?pin|mpin|pin)\b", re.IGNORECASE)

    # Field name rule lists (matched against leaf key normalized lowercase)
    _OTP_KEYS = re.compile(r"(?:^|[_\-.])(otp|one_?time_?pass(?:word)?|verification_?code|auth_?code)(?:$|[_\-.])")
    _PIN_KEYS = re.compile(r"(?:^|[_\-.])(pin|mpin|upi_?pin|atm_?pin|security_?pin|passcode)(?:$|[_\-.])")
    _PASSWORD_KEYS = re.compile(r"(?:^|[_\-.])(password|passwd|pwd|secret|pass)(?:$|[_\-.])")
    _EMAIL_KEYS = re.compile(r"(?:^|[_\-.])(email|e_?mail|mail)(?:$|[_\-.])")
    _PHONE_KEYS = re.compile(r"(?:^|[_\-.])(phone|mobile|mob|contact_?no|phone_?no|phone_?number|mobile_?number|tel)(?:$|[_\-.])")
    _ACCOUNT_KEYS = re.compile(r"(?:^|[_\-.])(account|acct|acc_?no|acc_?num|account_?no|account_?num|account_?number|bank_?account|bank_?account_?number|beneficiary_?account)(?:$|[_\-.])")
    _AMOUNT_KEYS = re.compile(r"(?:^|[_\-.])(amount|amt|total|price|txn_?amount|transfer_?amount|payment_?amount)(?:$|[_\-.])")

    @classmethod
    def _normalize_key(cls, key: str) -> str:
        # Convert camelCase to snake_case for accurate rule matching
        s1 = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", key)
        return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s1).lower()

    @classmethod
    def flatten(cls, obj: Any, prefix: str = "") -> List[Tuple[str, Any]]:
        """Recursively flatten nested dicts/lists into (dot_path, leaf_value) pairs."""
        items: List[Tuple[str, Any]] = []
        if isinstance(obj, dict):
            for k, v in obj.items():
                path = f"{prefix}.{k}" if prefix else str(k)
                if isinstance(v, (dict, list)):
                    items.extend(cls.flatten(v, path))
                else:
                    items.append((path, v))
        elif isinstance(obj, list):
            for idx, v in enumerate(obj):
                path = f"{prefix}[{idx}]"
                if isinstance(v, (dict, list)):
                    items.extend(cls.flatten(v, path))
                else:
                    items.append((path, v))
        else:
            items.append((prefix or "value", obj))
        return items

    @classmethod
    def detect_field(cls, field_name: str, value: Any) -> StructuredDetection:
        leaf_key = field_name.split(".")[-1].split("[")[0]
        norm_key = cls._normalize_key(leaf_key)
        val_str = "" if value is None else str(value).strip()
        digits_only = re.sub(r"[\s\-]", "", val_str)

        # 1. Critical authentication rules FIRST (PL4)
        if cls._OTP_KEYS.search(norm_key):
            return StructuredDetection(field_name, value, DataType.OTP, 0.99, "FieldRuleDetector")
        if cls._PIN_KEYS.search(norm_key):
            return StructuredDetection(field_name, value, DataType.PIN, 0.99, "FieldRuleDetector")
        if cls._PASSWORD_KEYS.search(norm_key):
            return StructuredDetection(field_name, value, DataType.PASSWORD, 0.99, "FieldRuleDetector")

        # 2. Personal & financial field-name rules (PL2 / PL3)
        if cls._EMAIL_KEYS.search(norm_key):
            return StructuredDetection(field_name, value, DataType.EMAIL, 0.97, "FieldRuleDetector")
        if cls._ACCOUNT_KEYS.search(norm_key):
            return StructuredDetection(field_name, value, DataType.ACCOUNT_NUMBER, 0.97, "FieldRuleDetector")
        if cls._PHONE_KEYS.search(norm_key):
            return StructuredDetection(field_name, value, DataType.PHONE, 0.97, "FieldRuleDetector")
        if cls._AMOUNT_KEYS.search(norm_key):
            return StructuredDetection(field_name, value, DataType.AMOUNT, 0.96, "FieldRuleDetector")

        # 3. Value-based regex detection (when field name is generic like "info" or "value")
        if val_str:
            if cls._EMAIL_RE.match(val_str):
                return StructuredDetection(field_name, value, DataType.EMAIL, 0.98, "RegexValueDetector")
            if cls._CURRENCY_RE.match(val_str):
                return StructuredDetection(field_name, value, DataType.AMOUNT, 0.92, "RegexValueDetector")
            if cls._OTP_TEXT_RE.search(val_str) and re.search(r"\b\d{4,8}\b", val_str):
                return StructuredDetection(field_name, value, DataType.OTP, 0.88, "RegexValueDetector")
            if cls._PIN_TEXT_RE.search(val_str) and re.search(r"\b\d{4,6}\b", val_str):
                return StructuredDetection(field_name, value, DataType.PIN, 0.88, "RegexValueDetector")
            # Disambiguate Account Number (11-18 digits) vs Phone (10 digits)
            if cls._ACCOUNT_RE.match(digits_only) and not val_str.startswith("+"):
                return StructuredDetection(field_name, value, DataType.ACCOUNT_NUMBER, 0.85, "RegexValueDetector")
            if cls._PHONE_RE.match(val_str) and len(re.sub(r"\D", "", val_str)) in (10, 12):
                # 12 digits only treated as phone if formatted with + or separators
                if len(re.sub(r"\D", "", val_str)) == 10 or val_str.startswith("+") or "-" in val_str or " " in val_str:
                    return StructuredDetection(field_name, value, DataType.PHONE, 0.88, "RegexValueDetector")

        # 4. General non-sensitive information (PL1)
        return StructuredDetection(field_name, value, DataType.GENERAL, 0.90, "DefaultRule")

    @classmethod
    def detect_json(cls, data: Dict[str, Any]) -> List[StructuredDetection]:
        detections: List[StructuredDetection] = []
        for field_name, value in cls.flatten(data):
            detections.append(cls.detect_field(field_name, value))
        return detections
