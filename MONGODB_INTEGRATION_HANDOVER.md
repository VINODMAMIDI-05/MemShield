# MongoDB Integration Handover Guide (For Dev 1)

**Project:** MemShield-UPI — Destination-Aware Privacy Protection Middleware  
**Prepared For:** Dev 1 (MongoDB persistence, collections, auth persistence, audit log persistence, DB testing)  
**Key Principle:** Core detection, classification, policy, protection, and destination simulator logic are **100% database-independent**. You only need to implement the 3 repository ABCs and swap them in `backend/app/repositories/provider.py`.

---

## 1. APIs Created / Updated

| Method & Endpoint | Request Schema | Response Schema | Currently Uses |
| :--- | :--- | :--- | :--- |
| `GET /api/health` | — | `{ status, service, title, engine_status, persistence_mode, mongodb_status }` | Live `ping_mongo()` check + `get_persistence_mode()` |
| `POST /api/v1/detection/scan` | `{ data: dict \| str }` | `ScanResponse` (`request_id`, `detected_fields[]`, `total_detected`, `has_critical_fields`, `timestamp`) | Stateless (no DB) |
| `POST /api/v1/protection/sanitize` | `{ data: dict, destination: "BANK"\|"AI"\|"ANALYTICS", session_id?: str }` | `MiddlewareProcessResponse` (`request_id`, `destination`, `workflow[]`, `detected_fields[]`, `privacy_levels`, `protection_actions`, `protected_output`, `destination_response`, `blocked_fields[]`, `audit_status`, `persistence_mode`, `audit_entries[]`, `timestamp`) | `AuditRepository`, `RequestRepository`, `DestinationLogRepository` |
| `GET /api/v1/policies` | — | `{ disclaimer, destinations[], privacy_levels[], matrix[] }` | `PolicyEngine` (stateless; optionally backed by `policy_rules`) |
| `GET /api/v1/destinations` | Query: `destination?`, `limit=20` | `{ destinations[], deliveries: { BANK: [], AI: [], ANALYTICS: [] }, persistence_mode, note }` | `DestinationLogRepository` |
| `GET /api/v1/audit` | Query: `destination?`, `privacy_level?`, `action?`, `request_id?`, `limit=100` | `{ records: AuditRecord[], total, persistence_mode, note }` | `AuditRepository` |
| `GET /api/v1/dashboard/stats` | — | `DashboardStatsResponse` (`total_requests`, `total_sensitive_detected`, `total_protected_fields`, `total_blocked_fields`, `bank_requests`, `ai_requests`, `analytics_requests`, `recent_activity[]`, `persistence_mode`, `note`) | `RequestRepository` + `AuditRepository` |

*Phase 1 MongoDB routes preserved untouched:* `/api/v1/health`, `/api/v1/auth/*`, `/api/v1/sessions/*`, `/api/v1/policies/custom`, `/api/v1/policies` (`POST/PUT/DELETE`), `/api/v1/protection/sanitize-text`, `/api/v1/audit/atlas`, `/api/v1/audit/{id}`, `/api/v1/dashboard`, `/api/v1/ai/*`, `/api/v1/outputs/*`.

---

## 2. Exact Repository Interfaces to Implement

Defined in `backend/app/repositories/interfaces.py`. Create `backend/app/repositories/mongo.py` implementing these three ABCs with Motor (`AsyncIOMotorDatabase`):

### `AuditRepository`
```python
async def save_many(self, records: List[Dict[str, Any]]) -> None
async def list_records(
    self,
    destination: Optional[str] = None,
    privacy_level: Optional[str] = None,
    action: Optional[str] = None,
    request_id: Optional[str] = None,
    limit: int = 100,
) -> List[Dict[str, Any]]
async def count_by_action(self) -> Dict[str, int]
```

### `RequestRepository`
```python
async def save_request(self, record: Dict[str, Any]) -> None
async def get_stats(self) -> Dict[str, int]
# Must return keys:
# total_requests, bank_requests, ai_requests, analytics_requests,
# total_sensitive_detected, total_protected_fields, total_blocked_fields
```

### `DestinationLogRepository`
```python
async def save_delivery(self, record: Dict[str, Any]) -> None
async def list_deliveries(
    self,
    destination: Optional[str] = None,
    limit: int = 20,
) -> List[Dict[str, Any]]
```

### Single Integration Switch Point
Update `backend/app/repositories/provider.py` so that:
- `get_persistence_mode()` returns `"MONGODB"`
- `get_audit_repository()` returns `MongoAuditRepository(db)`
- `get_request_repository()` returns `MongoRequestRepository(db)`
- `get_destination_log_repository()` returns `MongoDestinationLogRepository(db)`

*(No changes required inside `orchestrator.py`, `detector/`, `classifier/`, `policy/`, `protection/`, or `destinations/`!)*

---

## 3. MongoDB Collections Required (Database: `memshield_upi`)

| Collection | Sample Document Fields | Notes / Indexes |
| :--- | :--- | :--- |
| `audit_logs` | `id`, `request_id`, `field_name`, `data_type`, `privacy_level`, `destination`, `protection_action`, `status`, `persistence_mode`, `timestamp` (optional `user_id`, `sha256_hash`) | Sort index on `timestamp DESC`; filter indexes on `destination`, `privacy_level`, `protection_action`, `request_id`. **Never store raw OTP, PIN, password, or sensitive financial values.** |
| `requests` | `request_id`, `destination`, `processing_status`, `sensitive_detected`, `protected_fields`, `blocked_fields`, `fields_received`, `timestamp` | Unique index on `request_id`; index on `destination`, `timestamp DESC`. Aggregate for `get_stats()`. |
| `destination_deliveries` | `request_id`, `destination`, `status`, `confirmation`, `fields_received[]`, `blocked_fields[]`, `payload` (permitted protected fields only), `timestamp` | Index on `(destination, timestamp DESC)`. Blocked fields must never exist inside `payload`. |
| `policy_rules` *(optional override)* | `data_type`, `destination`, `privacy_level`, `action`, `enabled` | Existing collection from Phase 1; default matrix lives in `PolicyEngine`. |
| `users`, `settings`, `sessions` | Already defined in Phase 1 `backend/app/models/documents.py` | Existing auth & session collections. |
| `token_vault` *(optional future)* | `token`, `encrypted_value`, `data_type`, `created_at` | Required **only** if reversible tokenization is ever added. Currently tokens are opaque and non-reversible. |

---

## 4. Audit Persistence Requirements

1. Store **every** field-level decision (`ALLOW`, `MASK`, `TOKENIZE`, `ANONYMIZE`, `PSEUDONYMIZE`, `BLOCK`).
2. **Never** persist raw OTP, PIN, password, full phone number, full email, or full account number.
3. Preserve `timestamp` in UTC (`timezone.utc`).
4. Return `id` (string), **not** raw MongoDB `ObjectId`, and strip `_id` before returning JSON.
5. Do not silently swallow MongoDB write failures — raise/return HTTP `500` or `503` if persistence fails.
6. Set `persistence_mode: "MONGODB"` so the frontend automatically switches its status badges from `IN_MEMORY_TEMP` to `MONGODB`.

---

## 5. Temporary In-Memory Components to Replace

- `backend/app/repositories/memory.py` (`InMemoryAuditRepository`, `InMemoryRequestRepository`, `InMemoryDestinationLogRepository`)
- `PERSISTENCE_MODE = "IN_MEMORY_TEMP"` inside `backend/app/repositories/provider.py`

*Note:* Keep `memory.py` only if you want fast offline unit tests without a running MongoDB server; production/demo runtime should use the MongoDB implementations via `provider.py`.

---

## 6. Exact Tasks Remaining for Dev 1

1. Connect to local MongoDB or MongoDB Atlas using `MONGODB_URI` and `MONGODB_DB_NAME=memshield_upi` (verify Phase 1 `backend/app/db/mongodb.py`).
2. Add indexes for `destination_deliveries` and confirm `audit_logs`/`requests` indexes match the fields above.
3. Create `backend/app/repositories/mongo.py` implementing `AuditRepository`, `RequestRepository`, and `DestinationLogRepository` using Motor.
4. Update `backend/app/repositories/provider.py` to return the MongoDB implementations and set `persistence_mode = "MONGODB"`.
5. Run live MongoDB integration tests in `backend/app/tests/test_api.py` (currently skipped when no MongoDB is running at `localhost:27017`) and add persistence tests confirming audit/request/delivery documents survive server restarts.
6. *(Optional)* Add authenticated `user_id` scoping to `POST /api/v1/protection/sanitize`, `GET /api/v1/audit`, `GET /api/v1/destinations`, and `GET /api/v1/dashboard/stats` once frontend login is re-enabled.
7. *(Optional)* Build an encrypted `token_vault` collection if reversible tokenization is desired for Bank demos.
