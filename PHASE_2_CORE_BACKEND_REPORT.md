# Phase 2 — Core Backend Report (MemShield-UPI)

**Project:** MemShield-UPI — Destination-Aware Privacy Protection Middleware  
**Developer Scope:** Core engine services, destination simulators, FastAPI middleware APIs, repository boundary, and backend tests (MongoDB architecture left intact for Dev 1).  
**Status:** Complete; all 17 new middleware tests + 4 core tests + 2 MongoDB-down checks passed (`23 passed, 2 skipped`).

---

## 1. Core Modules Created / Updated

| File | Purpose |
| :--- | :--- |
| `backend/app/schemas/enums.py` | Added `PrivacyLevel` (`PL1`–`PL4`), `Destination` (`BANK`, `AI`, `ANALYTICS`), `DataType` (`GENERAL`, `EMAIL`, `PHONE`, `ACCOUNT_NUMBER`, `AMOUNT`, `OTP`, `PIN`, `PASSWORD` + legacy types), and `PolicyAction` (`ALLOW`, `MASK`, `TOKENIZE`, `ANONYMIZE`, `PSEUDONYMIZE`, `BLOCK`). |
| `backend/app/schemas/middleware.py` | Pydantic request/response contracts for `/scan`, `/sanitize`, `/policies`, `/audit`, and `/dashboard/stats`. |
| `backend/app/engine/detector/structured.py` | Recursive structured/nested JSON detector (`StructuredDataDetector`) using field-name rules first and value-based regex disambiguation second (prevents confusing 10-digit phones, 11–18 digit account numbers, currency amounts, OTPs, and PINs). |
| `backend/app/engine/detector/keyword.py` | Extended raw-text keyword detector with `otp`, distinct `pin` types, missing `token` alternation, and min-length `3` specifically for `cvv`/`pin`/`otp`/`mpin`. |
| `backend/app/engine/classifier/classifier.py` | Added `PrivacyClassifier` implementing `PL1`–`PL4` classification with metadata (`PRIVACY_LEVEL_METADATA`). Retained legacy `EntityClassifier` for compatibility. |
| `backend/app/engine/policy/policy.py` | Added destination-aware `DESTINATION_POLICY_MATRIX`, `validate_destination()` (rejects unknown destinations), `decide(data_type, destination)`, and `get_matrix_rows()`. Retained legacy `evaluate()`. |
| `backend/app/engine/protection/protector.py` | Added `DataProtector` implementing `ALLOW`, `MASK`, `TOKENIZE`, `ANONYMIZE`, `PSEUDONYMIZE`, and `BLOCK` (`[BLOCKED — NOT SENT]`). |
| `backend/app/destinations/{base,bank,ai,analytics,router}.py` | Three local academic destination simulators (`BankSimulator`, `AISimulator`, `AnalyticsSimulator`) + `DestinationRouter`. Never connects to real banks, NPCI, or UPI networks. |
| `backend/app/repositories/{interfaces,memory,provider}.py` | Clean ABC interfaces (`AuditRepository`, `RequestRepository`, `DestinationLogRepository`), temporary in-memory implementations (`IN_MEMORY_TEMP`), and single swap-in `provider.py`. |
| `backend/app/engine/orchestrator.py` | `MiddlewareOrchestrator` executing `INPUT → DETECT → CLASSIFY → DECIDE → PROTECT → ROUTE → AUDIT` using injected repositories only (zero direct DB coupling). |

**Unchanged Dev 1 MongoDB files:** `backend/app/db/mongodb.py`, `backend/app/models/documents.py`, `backend/app/api/deps.py`, `auth.py`, `sessions.py`, `ai.py`, `outputs.py`, `speech.py`.

---

## 2. Backend APIs Implemented

| Method & Endpoint | Description | Database Status |
| :--- | :--- | :--- |
| `GET /api/health` | Core service health check (`service`, `engine_status`, `persistence_mode`, `mongodb_status`) | Does not fail if MongoDB is offline |
| `POST /api/v1/detection/scan` | Scans structured JSON or string; returns detected field names, data types, `PL1`–`PL4` (never raw PL4 secrets) | DB-independent |
| `POST /api/v1/protection/sanitize` | Runs full `DETECT → CLASSIFY → DECIDE → PROTECT → ROUTE → AUDIT` workflow; rejects unknown destinations with HTTP `400` | Uses repository interfaces (`IN_MEMORY_TEMP`) |
| `POST /api/v1/protection/sanitize-text` | Legacy raw-text sanitization endpoint preserved for Phase 1 MongoDB flow | Direct MongoDB (Dev 1) |
| `GET /api/v1/policies` | Returns authoritative backend destination-aware policy matrix + `PL1`–`PL4` definitions + academic disclaimer | DB-independent |
| `GET /api/v1/destinations` | Lists the 3 local simulators and recent protected payloads actually received | Uses `DestinationLogRepository` (`IN_MEMORY_TEMP`) |
| `GET /api/v1/audit` | Lists sanitized audit records with optional `destination`, `privacy_level`, `action`, `request_id`, `limit` filters | Uses `AuditRepository` (`IN_MEMORY_TEMP`) |
| `GET /api/v1/dashboard/stats` | Returns total requests, sensitive detected, protected fields, blocked fields, Bank/AI/Analytics counts, and recent activity | Uses `RequestRepository` + `AuditRepository` (`IN_MEMORY_TEMP`) |

---

## 3. Policy Matrix Enforced (Academic Demonstration Rules)

| Data Type | Level | Bank | AI | Analytics |
| :--- | :--- | :--- | :--- | :--- |
| EMAIL | PL2 | MASK | MASK | ANONYMIZE |
| PHONE | PL2 | MASK | MASK | ANONYMIZE |
| ACCOUNT_NUMBER | PL3 | TOKENIZE | MASK | ANONYMIZE |
| AMOUNT | PL3 | ALLOW | ALLOW | ANONYMIZE |
| OTP | PL4 | BLOCK | BLOCK | BLOCK |
| PIN | PL4 | BLOCK | BLOCK | BLOCK |
| PASSWORD | PL4 | BLOCK | BLOCK | BLOCK |

---

## 4. Protection Operations Verified

- `PHONE`: `9876543210` → `******3210`
- `EMAIL`: `demo@gmail.com` → `******@gmail.com`
- `ACCOUNT_NUMBER` (MASK): `123456789012` → `********9012`
- `ACCOUNT_NUMBER` (TOKENIZE): `TOK_ACC_<8-HEX>` *(clearly documented as opaque, non-reversible demo tokenization until Dev 1 builds an encrypted token vault)*
- `AMOUNT` (ANONYMIZE): bucketed range (e.g., `AMOUNT_RANGE_1000_4999`)
- `PSEUDONYMIZE`: `Vinod` → `USER_001` (consistent per-engine alias)
- `BLOCK`: `[BLOCKED — NOT SENT]` in middleware display; field **completely omitted** from destination simulator payload.
- `ALLOW`: original value passed through unchanged.

---

## 5. Security & Safety Guarantees

- Raw `OTP`, `PIN`, and `PASSWORD` values are **never** stored in audit records, detection scan previews, destination payloads, or middleware logs.
- Blocked fields are stripped from `permitted_payload` before `DestinationRouter.route()` calls any simulator.
- Unknown destinations are rejected with HTTP `400`.
- Temporary in-memory storage is explicitly tagged `persistence_mode: "IN_MEMORY_TEMP"` and never claims permanent storage.
- No SQLite, PostgreSQL, Supabase, or Firebase code was introduced.

---

## 6. Test Execution Results

Command: `cd backend && python -m pytest -v`  
Result: **Exit code `0` — `23 passed, 2 skipped` in `4.29s`**

- **`test_middleware.py` (17 tests):** All **PASSED**
  - Structured detection & phone/account/amount disambiguation
  - `PL1`–`PL4` privacy classification
  - All 7 × 3 destination policy matrix combinations (parametrized)
  - Invalid destination rejection (engine & HTTP `400`)
  - All 6 protection actions (`ALLOW`, `MASK`, `TOKENIZE`, `ANONYMIZE`, `PSEUDONYMIZE`, `BLOCK`)
  - `/api/health`, `/api/v1/policies`, `/api/v1/detection/scan` (no raw PL4 leak)
  - End-to-end `/api/v1/protection/sanitize` for `BANK`, `AI`, and `ANALYTICS`
  - `/api/v1/destinations`, `/api/v1/audit` filters, and `/api/v1/dashboard/stats`
- **`test_core.py` (4 tests):** All **PASSED**
- **`test_api.py` (4 tests):** **2 PASSED** (offline MongoDB HTTP `503` checks), **2 SKIPPED** (live MongoDB not running at `localhost:27017`)
