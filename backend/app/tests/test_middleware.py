import pytest
from fastapi.testclient import TestClient

from app.engine.classifier.classifier import PrivacyClassifier
from app.engine.detector.structured import StructuredDataDetector
from app.engine.policy.policy import PolicyEngine
from app.engine.protection.protector import BLOCKED_PLACEHOLDER, DataProtector
from app.main import app
from app.repositories.provider import reset_in_memory_repositories
from app.schemas.enums import DataType, Destination, PolicyAction, PrivacyLevel

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_temp_repos():
    reset_in_memory_repositories()
    yield
    reset_in_memory_repositories()


DUMMY_PAYLOAD = {
    "user": {
        "name": "Vinod",
        "email": "demo@gmail.com",
        "phone": "9876543210",
    },
    "payment": {
        "account_number": "123456789012",
        "amount": 2500,
        "note": "Hostel fee",
    },
    "auth": {
        "otp": "482910",
        "pin": "4321",
        "password": "DummyPassword@123",
    },
}


def test_structured_detection_and_disambiguation():
    dets = {d.field_name: d for d in StructuredDataDetector.detect_json(DUMMY_PAYLOAD)}

    assert dets["user.name"].data_type == DataType.GENERAL
    assert dets["user.email"].data_type == DataType.EMAIL
    assert dets["user.phone"].data_type == DataType.PHONE
    assert dets["payment.account_number"].data_type == DataType.ACCOUNT_NUMBER
    assert dets["payment.amount"].data_type == DataType.AMOUNT
    assert dets["auth.otp"].data_type == DataType.OTP
    assert dets["auth.pin"].data_type == DataType.PIN
    assert dets["auth.password"].data_type == DataType.PASSWORD

    # Generic field names disambiguated by value regex
    generic = {
        d.field_name: d
        for d in StructuredDataDetector.detect_json(
            {"f1": "9876543210", "f2": "123456789012", "f3": "demo@gmail.com", "f4": "₹1500"}
        )
    }
    assert generic["f1"].data_type == DataType.PHONE
    assert generic["f2"].data_type == DataType.ACCOUNT_NUMBER
    assert generic["f3"].data_type == DataType.EMAIL
    assert generic["f4"].data_type == DataType.AMOUNT


def test_privacy_classification_pl1_to_pl4():
    assert PrivacyClassifier.classify(DataType.GENERAL) == PrivacyLevel.PL1
    assert PrivacyClassifier.classify(DataType.EMAIL) == PrivacyLevel.PL2
    assert PrivacyClassifier.classify(DataType.PHONE) == PrivacyLevel.PL2
    assert PrivacyClassifier.classify(DataType.ACCOUNT_NUMBER) == PrivacyLevel.PL3
    assert PrivacyClassifier.classify(DataType.AMOUNT) == PrivacyLevel.PL3
    assert PrivacyClassifier.classify(DataType.OTP) == PrivacyLevel.PL4
    assert PrivacyClassifier.classify(DataType.PIN) == PrivacyLevel.PL4
    assert PrivacyClassifier.classify(DataType.PASSWORD) == PrivacyLevel.PL4


@pytest.mark.parametrize(
    "data_type,bank_act,ai_act,analytics_act",
    [
        (DataType.EMAIL, PolicyAction.MASK, PolicyAction.MASK, PolicyAction.ANONYMIZE),
        (DataType.PHONE, PolicyAction.MASK, PolicyAction.MASK, PolicyAction.ANONYMIZE),
        (DataType.ACCOUNT_NUMBER, PolicyAction.TOKENIZE, PolicyAction.MASK, PolicyAction.ANONYMIZE),
        (DataType.AMOUNT, PolicyAction.ALLOW, PolicyAction.ALLOW, PolicyAction.ANONYMIZE),
        (DataType.OTP, PolicyAction.BLOCK, PolicyAction.BLOCK, PolicyAction.BLOCK),
        (DataType.PIN, PolicyAction.BLOCK, PolicyAction.BLOCK, PolicyAction.BLOCK),
        (DataType.PASSWORD, PolicyAction.BLOCK, PolicyAction.BLOCK, PolicyAction.BLOCK),
    ],
)
def test_destination_policy_matrix(data_type, bank_act, ai_act, analytics_act):
    assert PolicyEngine.decide(data_type, Destination.BANK) == bank_act
    assert PolicyEngine.decide(data_type, Destination.AI) == ai_act
    assert PolicyEngine.decide(data_type, Destination.ANALYTICS) == analytics_act


def test_invalid_destination_rejected_by_engine():
    with pytest.raises(ValueError):
        PolicyEngine.validate_destination("EXTERNAL_BANK")


def test_protection_actions():
    p = DataProtector()

    assert p.protect("9876543210", DataType.PHONE, PolicyAction.MASK) == "******3210"
    assert p.protect("demo@gmail.com", DataType.EMAIL, PolicyAction.MASK) == "******@gmail.com"
    assert p.protect("123456789012", DataType.ACCOUNT_NUMBER, PolicyAction.MASK) == "********9012"
    assert p.protect("Vinod", DataType.GENERAL, PolicyAction.PSEUDONYMIZE) == "USER_001"
    assert p.protect("Vinod", DataType.GENERAL, PolicyAction.PSEUDONYMIZE) == "USER_001"
    assert p.protect("482910", DataType.OTP, PolicyAction.BLOCK) == BLOCKED_PLACEHOLDER
    assert p.protect(2500, DataType.AMOUNT, PolicyAction.ALLOW) == 2500

    tok = p.protect("123456789012", DataType.ACCOUNT_NUMBER, PolicyAction.TOKENIZE)
    assert tok.startswith("TOK_ACC_")
    assert "123456789012" not in tok

    anon_amt = p.protect(2500, DataType.AMOUNT, PolicyAction.ANONYMIZE)
    assert anon_amt == "AMOUNT_RANGE_1000_4999"
    assert p.protect("demo@gmail.com", DataType.EMAIL, PolicyAction.ANONYMIZE) == "[ANONYMIZED_EMAIL]"


def test_api_health_policies_and_scan():
    res_health = client.get("/api/health")
    assert res_health.status_code == 200
    assert res_health.json()["service"] == "MemShield-UPI"
    assert res_health.json()["persistence_mode"] == "IN_MEMORY_TEMP"

    res_pol = client.get("/api/v1/policies")
    assert res_pol.status_code == 200
    body = res_pol.json()
    assert len(body["matrix"]) == 7
    assert len(body["privacy_levels"]) == 4

    res_scan = client.post("/api/v1/detection/scan", json={"data": DUMMY_PAYLOAD})
    assert res_scan.status_code == 200
    scan_data = res_scan.json()
    assert scan_data["has_critical_fields"] is True
    assert scan_data["total_detected"] == 7
    # Ensure NO raw OTP, PIN, or password is leaked
    scan_str = str(scan_data)
    assert "482910" not in scan_str
    assert "DummyPassword@123" not in scan_str
    assert '"4321"' not in scan_str


@pytest.mark.parametrize("dest", ["BANK", "AI", "ANALYTICS"])
def test_end_to_end_sanitize_all_destinations(dest):
    res = client.post(
        "/api/v1/protection/sanitize",
        json={"data": DUMMY_PAYLOAD, "destination": dest},
    )
    assert res.status_code == 200
    data = res.json()

    assert data["destination"] == dest
    assert data["persistence_mode"] == "IN_MEMORY_TEMP"
    assert set(data["blocked_fields"]) == {"auth.otp", "auth.pin", "auth.password"}
    assert "auth" not in data["destination_response"]["payload"]
    assert data["protected_output"]["auth"]["otp"] == BLOCKED_PLACEHOLDER

    # Verify ZERO raw PL4 secrets anywhere in response
    serialized = str(data)
    assert "482910" not in serialized
    assert "DummyPassword@123" not in serialized

    if dest == "BANK":
        assert data["destination_response"]["payload"]["user"]["email"] == "******@gmail.com"
        assert data["destination_response"]["payload"]["user"]["phone"] == "******3210"
        assert data["destination_response"]["payload"]["payment"]["account_number"].startswith("TOK_ACC_")
        assert data["destination_response"]["payload"]["payment"]["amount"] == 2500
    elif dest == "AI":
        assert data["destination_response"]["payload"]["user"]["email"] == "******@gmail.com"
        assert data["destination_response"]["payload"]["payment"]["account_number"] == "********9012"
        assert data["destination_response"]["payload"]["payment"]["amount"] == 2500
    else:  # ANALYTICS
        assert data["destination_response"]["payload"]["user"]["email"] == "[ANONYMIZED_EMAIL]"
        assert data["destination_response"]["payload"]["user"]["phone"] == "[ANONYMIZED_PHONE]"
        assert data["destination_response"]["payload"]["payment"]["account_number"] == "[ANONYMIZED_ACCOUNT]"
        assert data["destination_response"]["payload"]["payment"]["amount"] == "AMOUNT_RANGE_1000_4999"


def test_invalid_destination_api_returns_400():
    res = client.post(
        "/api/v1/protection/sanitize",
        json={"data": {"email": "demo@gmail.com"}, "destination": "UNKNOWN_DEST"},
    )
    assert res.status_code == 400
    assert "Unknown destination" in res.json()["detail"]


def test_destinations_audit_and_dashboard_stats():
    for dest in ("BANK", "AI", "ANALYTICS"):
        assert client.post(
            "/api/v1/protection/sanitize",
            json={"data": DUMMY_PAYLOAD, "destination": dest},
        ).status_code == 200

    res_dest = client.get("/api/v1/destinations")
    assert res_dest.status_code == 200
    deliveries = res_dest.json()["deliveries"]
    assert len(deliveries["BANK"]) == 1
    assert len(deliveries["AI"]) == 1
    assert len(deliveries["ANALYTICS"]) == 1
    assert "482910" not in str(deliveries)

    res_audit = client.get("/api/v1/audit?destination=BANK&privacy_level=PL4")
    assert res_audit.status_code == 200
    audit_body = res_audit.json()
    assert audit_body["total"] == 3
    assert audit_body["persistence_mode"] == "IN_MEMORY_TEMP"
    assert "482910" not in str(audit_body)
    assert "DummyPassword@123" not in str(audit_body)

    res_stats = client.get("/api/v1/dashboard/stats")
    assert res_stats.status_code == 200
    stats = res_stats.json()
    assert stats["total_requests"] == 3
    assert stats["bank_requests"] == 1
    assert stats["ai_requests"] == 1
    assert stats["analytics_requests"] == 1
    assert stats["total_blocked_fields"] == 9
    assert stats["persistence_mode"] == "IN_MEMORY_TEMP"
