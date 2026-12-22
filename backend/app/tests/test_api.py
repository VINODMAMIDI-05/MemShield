import os
import uuid
import pytest
from fastapi.testclient import TestClient
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from app.core.config import settings
from app.db import mongodb
from app.main import app

TEST_MONGODB_URI = os.getenv("TEST_MONGODB_URI") or os.getenv("MONGODB_URI") or "mongodb://localhost:27017/"
TEST_DB_NAME = os.getenv("TEST_MONGODB_DB_NAME", "memshield_upi_test")


def _mongo_is_reachable() -> bool:
    try:
        client = MongoClient(TEST_MONGODB_URI, serverSelectionTimeoutMS=1500)
        client.admin.command("ping")
        client.close()
        return True
    except PyMongoError:
        return False


MONGO_AVAILABLE = _mongo_is_reachable()


def test_health_reports_unhealthy_when_mongodb_unavailable(monkeypatch):
    """Verify no silent fallback: API must report HTTP 503 when MongoDB is disconnected."""
    monkeypatch.setattr(mongodb, "mongo_client", None)
    monkeypatch.setattr(mongodb, "mongo_db", None)

    client = TestClient(app)
    response = client.get("/api/v1/health")
    assert response.status_code == 503
    data = response.json()
    assert data["status"] == "unhealthy"
    assert data["database"] == "unhealthy"
    assert data["database_type"] == "mongodb"
    assert data["mongodb_vault"] == "disconnected"
    # Must never expose MONGODB_URI credentials in API responses
    assert "mongodb://" not in str(data)
    assert "mongodb+srv://" not in str(data)


def test_auth_fails_explicitly_when_mongodb_unavailable(monkeypatch):
    """Verify database-backed endpoints return HTTP 503 instead of faking success."""
    monkeypatch.setattr(mongodb, "mongo_client", None)
    monkeypatch.setattr(mongodb, "mongo_db", None)

    client = TestClient(app)
    response = client.post(
        "/api/v1/auth/register",
        json={"name": "Alice", "email": "alice@example.com", "password": "strongpassword123"},
    )
    assert response.status_code == 503


@pytest.fixture
def live_mongo_client(monkeypatch):
    if not MONGO_AVAILABLE:
        pytest.skip(f"MongoDB not reachable at {TEST_MONGODB_URI}")

    monkeypatch.setattr(settings, "MONGODB_URI", TEST_MONGODB_URI)
    monkeypatch.setattr(settings, "MONGODB_DB_NAME", TEST_DB_NAME)

    sync_client = MongoClient(TEST_MONGODB_URI, serverSelectionTimeoutMS=2000)
    sync_client.drop_database(TEST_DB_NAME)

    with TestClient(app) as client:
        yield client

    sync_client.drop_database(TEST_DB_NAME)
    sync_client.close()


@pytest.mark.skipif(not MONGO_AVAILABLE, reason="Live MongoDB server not reachable for integration tests")
def test_health_with_live_mongodb(live_mongo_client):
    res = live_mongo_client.get("/api/v1/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["database"] == "healthy"
    assert data["database_type"] == "mongodb"
    assert data["database_name"] == TEST_DB_NAME
    assert data["mongodb_vault"] == "connected"


@pytest.mark.skipif(not MONGO_AVAILABLE, reason="Live MongoDB server not reachable for integration tests")
def test_mongodb_end_to_end_flow_and_user_isolation(live_mongo_client):
    client = live_mongo_client
    unique_suffix = uuid.uuid4().hex[:6]

    # 1. Register user A
    email_a = f"alice_{unique_suffix}@example.com"
    res_reg_a = client.post(
        "/api/v1/auth/register",
        json={"name": "Alice", "email": email_a, "password": "strongpassword123"},
    )
    assert res_reg_a.status_code == 201
    token_a = res_reg_a.json()["access_token"]
    headers_a = {"Authorization": f"Bearer {token_a}"}
    assert "password_hash" not in res_reg_a.json()["user"]

    # 2. Login with wrong password fails
    res_bad = client.post(
        "/api/v1/auth/login",
        json={"email": email_a, "password": "wrongpassword"},
    )
    assert res_bad.status_code == 401

    # 3. Login with valid credentials succeeds
    res_login = client.post(
        "/api/v1/auth/login",
        json={"email": email_a, "password": "strongpassword123"},
    )
    assert res_login.status_code == 200
    assert "access_token" in res_login.json()

    # 4. /me works
    res_me = client.get("/api/v1/auth/me", headers=headers_a)
    assert res_me.status_code == 200
    assert res_me.json()["email"] == email_a

    # 5. Create & start session
    res_sess = client.post("/api/v1/sessions", json={"source": "upi_demo"}, headers=headers_a)
    assert res_sess.status_code == 201
    session_id = res_sess.json()["id"]

    res_start = client.post(f"/api/v1/sessions/{session_id}/start", headers=headers_a)
    assert res_start.status_code == 200
    assert res_start.json()["status"] == "ACTIVE"

    # 6. Policy CRUD persistence
    res_pol = client.post(
        "/api/v1/policies",
        json={
            "scope": "USER",
            "data_type": "EMAIL",
            "sensitivity": "CONFIDENTIAL",
            "destination": "AI",
            "action": "MASK",
            "enabled": True,
        },
        headers=headers_a,
    )
    assert res_pol.status_code == 201
    policy_id = res_pol.json()["id"]
    assert len(client.get("/api/v1/policies", headers=headers_a).json()) == 1

    # 7. Sanitize content & verify detection/audit/dashboard persistence
    res_protect = client.post(
        "/api/v1/protection/sanitize",
        json={
            "session_id": session_id,
            "content": "My private email is alice.smith@example.com",
            "source": "transcript",
            "destination": "AI",
        },
        headers=headers_a,
    )
    assert res_protect.status_code == 200
    assert res_protect.json()["safe_content"] == "My private email is [EMAIL REDACTED]"

    res_hist = client.get("/api/v1/detection/history", headers=headers_a)
    assert res_hist.status_code == 200
    assert len(res_hist.json()) == 1

    res_audit = client.get("/api/v1/audit", headers=headers_a)
    assert res_audit.status_code == 200
    assert len(res_audit.json()) >= 1
    # Verify raw email is NOT stored in audit log
    assert "alice.smith@example.com" not in str(res_audit.json())

    res_dash = client.get("/api/v1/dashboard", headers=headers_a)
    assert res_dash.status_code == 200
    dash = res_dash.json()
    assert dash["total_detected"] == 1
    assert dash["total_masked"] == 1
    assert dash["active_sessions"] == 1

    # 8. User isolation: Register user B and ensure B cannot access A's records
    res_reg_b = client.post(
        "/api/v1/auth/register",
        json={"name": "Bob", "email": f"bob_{unique_suffix}@example.com", "password": "strongpassword123"},
    )
    assert res_reg_b.status_code == 201
    headers_b = {"Authorization": f"Bearer {res_reg_b.json()['access_token']}"}

    assert client.get(f"/api/v1/sessions/{session_id}", headers=headers_b).status_code == 404
    assert client.get(f"/api/v1/policies/{policy_id}", headers=headers_b).status_code == 404
    assert client.get("/api/v1/audit/atlas", headers=headers_b).json() == []
    assert client.get("/api/v1/ai/memory/atlas", headers=headers_b).json() == []
