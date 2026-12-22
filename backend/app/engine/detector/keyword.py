import re
from typing import Dict, List

from app.engine.detector.base import BaseDetector
from app.schemas.enums import DataType
from app.schemas.raw_detection import RawDetection


class KeywordDetector(BaseDetector):
    def __init__(self):
        # Scan for keywords followed by assignment or helper verb, then the secret value
        self.pattern = re.compile(
            r'\b(password|passwd|pwd|passcode|otp|one[-_]?time[-_]?password|upi[-_]?pin|atm[-_]?pin|mpin|pin|cvv|api[-_]?key|secret[-_]?key|auth[-_]?token|access[-_]?token|token|bank[-_]?account|account[-_]?number|account[-_]?no|acct[-_]?num)\b'
            r'\s*(?:is|set\s+to|has\s+been|[:=])\s*'
            r'["\'`]?([a-zA-Z0-9_\-@#$%^&*()!+={}[\]|\\:;<>,.?/~`]+)["\'`]?',
            re.IGNORECASE,
        )

        # Map keywords to appropriate DataType
        self.keyword_to_type: Dict[str, DataType] = {
            "password": DataType.PASSWORD,
            "passwd": DataType.PASSWORD,
            "pwd": DataType.PASSWORD,
            "passcode": DataType.PIN,
            "pin": DataType.PIN,
            "upi_pin": DataType.PIN,
            "upi-pin": DataType.PIN,
            "atm_pin": DataType.PIN,
            "atm-pin": DataType.PIN,
            "mpin": DataType.PIN,
            "otp": DataType.OTP,
            "one_time_password": DataType.OTP,
            "one-time-password": DataType.OTP,
            "cvv": DataType.PASSWORD,
            "api_key": DataType.API_KEY,
            "apikey": DataType.API_KEY,
            "api-key": DataType.API_KEY,
            "secret_key": DataType.API_KEY,
            "secret-key": DataType.API_KEY,
            "token": DataType.AUTH_TOKEN,
            "auth_token": DataType.AUTH_TOKEN,
            "auth-token": DataType.AUTH_TOKEN,
            "access_token": DataType.AUTH_TOKEN,
            "access-token": DataType.AUTH_TOKEN,
            "bank_account": DataType.ACCOUNT_NUMBER,
            "bank-account": DataType.ACCOUNT_NUMBER,
            "account_number": DataType.ACCOUNT_NUMBER,
            "account-number": DataType.ACCOUNT_NUMBER,
            "account_no": DataType.ACCOUNT_NUMBER,
            "account-no": DataType.ACCOUNT_NUMBER,
            "acct_num": DataType.ACCOUNT_NUMBER,
            "acct-num": DataType.ACCOUNT_NUMBER,
        }

    def detect(self, content: str) -> List[RawDetection]:
        detections: List[RawDetection] = []
        for match in self.pattern.finditer(content):
            keyword = match.group(1).lower()
            val = match.group(2)

            match_str = match.group(0)
            if not (match_str.endswith('"') or match_str.endswith("'") or match_str.endswith("`")):
                val = val.rstrip(".,!?;:")

            start_offset = match.start(2)
            end_offset = start_offset + len(val)

            data_type = self.keyword_to_type.get(keyword, DataType.PASSWORD)

            # Allow 3-digit CVVs / 4+ digit PINs & OTPs, ignore shorter noise for generic words
            min_len = 3 if keyword in ("cvv", "pin", "otp", "mpin") else 4
            if len(val) < min_len:
                continue

            detections.append(
                RawDetection(
                    type=data_type,
                    confidence=0.90 if data_type in (DataType.OTP, DataType.PIN, DataType.PASSWORD) else 0.82,
                    start=start_offset,
                    end=end_offset,
                    value=val,
                    detector_name="KeywordDetector",
                )
            )
        return detections
