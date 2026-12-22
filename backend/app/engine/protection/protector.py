import re
import uuid
from typing import Any, Dict, Optional

from app.schemas.enums import DataType, PolicyAction

BLOCKED_PLACEHOLDER = "[BLOCKED — NOT SENT]"


class DataProtector:
    """
    MemShield-UPI Data Protection Engine.
    Implements: ALLOW, MASK, TOKENIZE, ANONYMIZE, PSEUDONYMIZE, BLOCK.

    NOTE ON TOKENIZATION:
    This academic proof-of-concept generates opaque, non-reversible tokens
    (no raw secrets are stored in a token vault). Do NOT claim reversibility
    until Dev 1 implements a secure encrypted token vault in MongoDB.
    """

    def __init__(self) -> None:
        self._pseudonym_map: Dict[str, str] = {}
        self._pseudonym_counter = 0

    def mask(self, value: Any, data_type: DataType) -> str:
        s = "" if value is None else str(value).strip()
        if not s:
            return "******"

        if data_type == DataType.EMAIL and "@" in s:
            _, domain = s.split("@", 1)
            return f"******@{domain}"

        if data_type == DataType.PHONE:
            digits = re.sub(r"\D", "", s)
            if len(digits) >= 4:
                return f"******{digits[-4:]}"
            return "******"

        if data_type in (DataType.ACCOUNT_NUMBER, DataType.BANK_ACCOUNT, DataType.CREDIT_CARD):
            digits = re.sub(r"\D", "", s)
            if len(digits) >= 4:
                return f"{'*' * max(6, len(digits) - 4)}{digits[-4:]}"
            return "********"

        if len(s) <= 4:
            return "*" * len(s)
        return f"{'*' * (len(s) - 4)}{s[-4:]}"

    def tokenize(self, value: Any, data_type: DataType) -> str:
        """Return an opaque non-reversible demonstration token."""
        prefix_map = {
            DataType.ACCOUNT_NUMBER: "ACC",
            DataType.BANK_ACCOUNT: "ACC",
            DataType.CREDIT_CARD: "CRD",
            DataType.EMAIL: "EML",
            DataType.PHONE: "PHN",
        }
        prefix = prefix_map.get(data_type, "TOK")
        return f"TOK_{prefix}_{uuid.uuid4().hex[:8].upper()}"

    def anonymize(self, value: Any, data_type: DataType) -> str:
        """Irreversibly remove or generalize sensitive values."""
        if data_type == DataType.AMOUNT:
            s = re.sub(r"[^\d.]", "", str(value or ""))
            try:
                num = float(s)
                if num < 1000:
                    return "AMOUNT_RANGE_0_999"
                if num < 5000:
                    return "AMOUNT_RANGE_1000_4999"
                if num < 25000:
                    return "AMOUNT_RANGE_5000_24999"
                return "AMOUNT_RANGE_25000_PLUS"
            except ValueError:
                return "AMOUNT_ANONYMIZED"

        labels = {
            DataType.EMAIL: "[ANONYMIZED_EMAIL]",
            DataType.PHONE: "[ANONYMIZED_PHONE]",
            DataType.ACCOUNT_NUMBER: "[ANONYMIZED_ACCOUNT]",
            DataType.BANK_ACCOUNT: "[ANONYMIZED_ACCOUNT]",
            DataType.CREDIT_CARD: "[ANONYMIZED_CARD]",
        }
        return labels.get(data_type, "[ANONYMIZED]")

    def pseudonymize(self, value: Any, prefix: str = "USER") -> str:
        """Replace an identifier with a consistent per-engine alias (e.g. USER_001)."""
        key = str(value).strip().lower()
        if key not in self._pseudonym_map:
            self._pseudonym_counter += 1
            self._pseudonym_map[key] = f"{prefix}_{self._pseudonym_counter:03d}"
        return self._pseudonym_map[key]

    def protect(self, value: Any, data_type: DataType, action: PolicyAction) -> Any:
        if action == PolicyAction.ALLOW:
            return value
        if action == PolicyAction.MASK:
            return self.mask(value, data_type)
        if action == PolicyAction.TOKENIZE:
            return self.tokenize(value, data_type)
        if action == PolicyAction.ANONYMIZE:
            return self.anonymize(value, data_type)
        if action == PolicyAction.PSEUDONYMIZE:
            return self.pseudonymize(value)
        if action == PolicyAction.BLOCK:
            return BLOCKED_PLACEHOLDER
        # Fail-closed default
        return BLOCKED_PLACEHOLDER

    @staticmethod
    def safe_preview(value: Any, data_type: DataType, privacy_level: str, action: PolicyAction) -> str:
        """
        Return a safe preview string for API responses.
        Never exposes raw OTP, PIN, password, or full sensitive values.
        """
        if privacy_level == "PL4" or action == PolicyAction.BLOCK:
            return BLOCKED_PLACEHOLDER
        if action == PolicyAction.ALLOW:
            return str(value)
        # For masked/tokenized/anonymized fields, caller supplies protected output separately
        return "[PROTECTED]"
