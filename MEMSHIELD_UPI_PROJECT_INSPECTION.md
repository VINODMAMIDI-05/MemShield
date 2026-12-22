# MemShield-UPI — Existing Repository Inspection Report

**Project Name:** MemShield-UPI  
**Project Title:** Destination-Aware Privacy Protection Middleware  
**Repository:** https://github.com/VINODMAMIDI-05/MemShield.git  
**Live Frontend:** https://mem-shield.vercel.app/  
**Inspection Scope:** Complete static code inspection of the repository root, `apps/web/`, `backend/`, documentation, and configuration files.

> **Important Note on Verification:** Per strict inspection rules, no existing files were modified, no dependencies were installed, no servers were started, and no automated tests or production builds were executed. Every status below reflects what exists in source code. **No feature is claimed as runtime-verified or working without testing.**

---

## Executive Summary

The repository currently implements an **AI Privacy & Security Platform** named **MemShield** (focused on intercepting prompts before they reach an LLM or AI vector memory), rather than the target **MemShield-UPI: Destination-Aware Privacy Protection Middleware** for **Bank**, **AI**, and **Analytics**.

Key takeaways:

- **Frontend (`apps/web/`):** Well-structured React 19 + TypeScript + Vite + Tailwind CSS v4 dashboard with 8 tabs, 4 themes, and polished UI components — worth **preserving and adapting** rather than rebuilding. However, it uses an auto-login `"demo-token"`, silently swallows backend/auth errors with mock fallbacks, and displays several hardcoded metrics/logs.
- **Backend (`backend/`):** Clean FastAPI layout with modular detection/classification/policy/masking engine, JWT auth, and 10 route modules. However, it is **tightly coupled to SQLAlchemy/SQLite**, with MongoDB used only as an optional secondary vault for `audit_logs` and `ai_memory`.
- **Target Gap:** The current engine lacks **PL1–PL4 classification**, **OTP/Amount/distinct PIN & standalone Account Number detection**, **destination-aware policies (Bank, AI, Analytics)**, **Tokenization / Anonymization / Pseudonymization**, **simulated Bank & Analytics destinations**, and **MongoDB-only persistence**.

---

## A. Existing Project Overview

### Current Architecture

The repository is structured as a two-part web application:

1. **Frontend (`apps/web/`):** Single-page React dashboard that renders an overview screen, sanitization/AI playground, AI memory shield view, policy table, session vault, audit log table, SDK integration snippets, and settings panel. It communicates with `VITE_API_URL` (default `http://localhost:8000`) prefixed with `/api/v1`, falling back to local mock arrays and a simplified client-side regex sanitizer whenever backend requests fail.
2. **Backend (`backend/`):** FastAPI REST API exposing `/api/v1/*` routes for authentication, protection/sanitization, detection, policies, sessions, dashboard stats, audit logs, AI processing, speech transcription mock, and session output/PDF export.
3. **Database Layer (Hybrid — Non-compliant with Target):**
   - **Primary DB:** SQLAlchemy ORM configured via `DATABASE_URL` (default `sqlite:///./memshield.db`; comment also references PostgreSQL).
   - **Secondary DB:** Motor async MongoDB client configured via optional `MONGODB_URI`, targeting database `memshield_vault` with collections `audit_logs` and `ai_memory`.

### Current Technologies & Dependencies

| Layer | Technology / Package | Version / Source |
| :--- | :--- | :--- |
| Frontend Framework | React, React DOM | `^19.2.8` (`apps/web/package.json`) |
| Frontend Language | TypeScript | `~6.0.2` (`apps/web/package.json`) |
| Build Tool | Vite, `@vitejs/plugin-react` | `^8.2.0` / `^6.0.4` |
| Styling | Tailwind CSS, `@tailwindcss/postcss`, Autoprefixer | `^4.3.3` / `^10.5.4` |
| Icons | `lucide-react` | `^1.33.0` |
| Linter | `oxlint` | `^1.75.0` |
| Deployment Config | Vercel SPA rewrite | `apps/web/vercel.json` |
| Backend Framework | FastAPI, Uvicorn | `>=0.100.0` / `>=0.22.0` (`backend/requirements.txt`) |
| Validation / Config | Pydantic, `pydantic-settings`, `email-validator` | `>=2.0.0` |
| Relational ORM | SQLAlchemy | `>=2.0.0` *(must be removed)* |
| MongoDB Driver | Motor, PyMongo, `dnspython` | `>=3.3.0` / `>=4.6.0` / `>=2.4.0` |
| Auth / Crypto | `python-jose[cryptography]`, `bcrypt`, `passlib[bcrypt]` | `>=3.3.0` / `>=4.0.1` / `>=1.7.4` |
| HTTP / Upload / Test | `requests`, `python-multipart`, `pytest` | `>=2.31.0` / `>=0.0.6` / `>=7.3.0` |

### Root Config & Documentation Files

- `package.json`: Convenience scripts (`install:web`, `dev:web`, `dev:backend`, `dev`). Note that `dev:backend` runs `python -m uvicorn backend.app.main:app --reload --port 8000`, which **conflicts** with internal `from app...` imports inside `backend/app/` unless run from `backend/` or with `PYTHONPATH=backend`.
- `docker-compose.yml`: Defines `backend` and `web` services, references `./backend/Dockerfile` and `./apps/web/Dockerfile` (**neither Dockerfile exists**), and forces `DATABASE_URL=sqlite:////app/data/memshield.db` with a SQLite volume and no MongoDB service.
- `.env.example`: Lists `APP_ENV`, `APP_DEBUG`, `PORT`, `HOST`, `MONGODB_URI`, `JWT_SECRET`, `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `DATABASE_URL` (SQLite default + Postgres comment), `AI_PROVIDER`, `AI_API_KEY`, `AI_MODEL`.
- `apps/web/.env.example`: Lists `VITE_API_URL=http://localhost:8000`.
- `README.md` (477 lines): Describes generic MemShield AI platform with hybrid SQLite/Postgres + MongoDB Atlas architecture.
- `spec.md` (2906 lines): Original MemShield v1.0 specification (AI privacy middleware, not MemShield-UPI).
- `git log`: Only 2 commits (`87d18e4 Initial stage project`, `bd8e374 Deploy MemShield to Vercel`). No local `.env` or `.db` files exist in the working tree.

---

## B. Existing Folder Structure

Actual repository structure (excluding `.git`, `node_modules`, `__pycache__`, etc.):

```text
MemShield/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── package.json
├── README.md
├── spec.md
├── apps/
│   └── web/
│       ├── .env.example
│       ├── .gitignore
│       ├── .oxlintrc.json
│       ├── index.html
│       ├── package-lock.json
│       ├── package.json
│       ├── postcss.config.js
│       ├── README.md
│       ├── tailwind.config.js
│       ├── tsconfig.app.json
│       ├── tsconfig.json
│       ├── tsconfig.node.json
│       ├── vercel.json
│       ├── vite.config.ts
│       ├── public/
│       │   ├── favicon.svg
│       │   └── icons.svg
│       └── src/
│           ├── App.css
│           ├── App.tsx
│           ├── index.css
│           ├── main.tsx
│           ├── assets/
│           │   ├── hero.png
│           │   ├── react.svg
│           │   └── vite.svg
│           ├── components/
│           │   ├── AuthModal.tsx
│           │   ├── DataFlowBanner.tsx
│           │   ├── Header.tsx
│           │   ├── Sidebar.tsx
│           │   ├── ThemeSelector.tsx
│           │   └── tabs/
│           │       ├── AuditLogsTab.tsx
│           │       ├── IntegrationsTab.tsx
│           │       ├── MemoryShieldTab.tsx
│           │       ├── OverviewTab.tsx
│           │       ├── PoliciesTab.tsx
│           │       ├── ProtectionPlaygroundTab.tsx
│           │       ├── SessionsTab.tsx
│           │       └── SettingsTab.tsx
│           ├── data/
│           │   └── mockData.ts
│           ├── services/
│           │   └── api.ts
│           └── types/
│               └── index.ts
└── backend/
    ├── requirements.txt
    └── app/
        ├── main.py
        ├── api/
        │   ├── deps.py
        │   └── routes/
        │       ├── ai.py
        │       ├── audit.py
        │       ├── auth.py
        │       ├── dashboard.py
        │       ├── detection.py
        │       ├── outputs.py
        │       ├── policies.py
        │       ├── protection.py
        │       ├── sessions.py
        │       └── speech.py
        ├── core/
        │   ├── config.py
        │   └── security.py
        ├── db/
        │   ├── mongodb.py
        │   └── session.py
        ├── engine/
        │   ├── pipeline.py
        │   ├── classifier/
        │   │   └── classifier.py
        │   ├── detector/
        │   │   ├── base.py
        │   │   ├── keyword.py
        │   │   └── regex.py
        │   ├── masking/
        │   │   └── masking.py
        │   ├── policy/
        │   │   └── policy.py
        │   └── scoring/
        │       └── risk.py
        ├── integrations/
        │   └── ai/
        │       └── gateway.py
        ├── models/
        │   └── models.py
        ├── schemas/
        │   ├── db_schemas.py
        │   ├── enums.py
        │   ├── protection.py
        │   └── raw_detection.py
        └── tests/
            ├── test_api.py
            └── test_core.py
```

---

## C. Implemented Features

Features genuinely implemented in source code (not runtime-tested during this inspection):

1. **Modular Backend Protection Pipeline (`backend/app/engine/`):**
   - `BaseDetector` abstract interface (`detector/base.py`).
   - `RegexDetector` (`detector/regex.py`): Patterns for `EMAIL`, `PHONE` (US 3-3-4, Indian 5-5, 10-digit), `AADHAAR`, `PAN`, `CREDIT_CARD` (with Luhn validation), `API_KEY` (OpenAI/Stripe), `AUTH_TOKEN` (JWT), `PRIVATE_KEY` (PEM block).
   - `KeywordDetector` (`detector/keyword.py`): Assignment/verb regex detecting `password`, `passwd`, `pwd`, `passcode`, `pin`, `cvv`, `api_key`, `secret_key`, `auth_token`, `access_token`, `bank_account`, `account_number`, `account_no`, `acct_num` (minimum value length 4).
   - `EntityClassifier` (`classifier/classifier.py`): Maps `DataType` to `INTERNAL`, `CONFIDENTIAL`, or `HIGHLY_CONFIDENTIAL` *(note: not PL1–PL4)*.
   - `RiskScoringEngine` (`scoring/risk.py`): Computes 0.0–1.0 risk score based on sensitivity × confidence (+0.10 for AI destinations) and maps to `LOW`, `MEDIUM`, `HIGH`, `CRITICAL`.
   - `PolicyEngine` (`policy/policy.py`): Evaluates `ALLOW`, `MASK`, `BLOCK` from `DEFAULT_POLICY` with optional `custom_policies` override *(not destination-aware)*.
   - `MaskingEngine` (`masking/masking.py`): Overlap resolution (`start` ascending, longest span tie-break), reverse-index replacement with `[<TYPE> REDACTED]` or `[<TYPE> BLOCKED]`, tracks `any_blocked`.
   - `ProtectionPipeline` (`pipeline.py`): Orchestrates Normalize → Detect → Classify/Score/Policy → Mask/Block → Fail-closed validation → Return `ProtectionResult`.
2. **Backend REST API Routes (`backend/app/api/routes/`):**
   - `auth.py`: `/register`, `/login` (form + JSON), `/me`, `/logout` using `bcrypt` hashing and `HS256` JWT tokens (`core/security.py`).
   - `policies.py`: Full CRUD (`GET`, `POST`, `GET /{id}`, `PUT /{id}`, `DELETE /{id}`) scoped to `owner_id`. *(Uses SQLAlchemy.)*
   - `sessions.py`: List, create, get, start, stop session lifecycle with `SESSION_CLEANUP` audit entry on stop. *(Uses SQLAlchemy.)*
   - `protection.py`: `POST /sanitize` runs `ProtectionPipeline`, persists `DetectionEvent`, `SanitizedContent`, SQLite `AuditLog`, MongoDB `audit_logs` (for `MASK`/`BLOCK`), MongoDB `ai_memory`, and updates session counters.
   - `detection.py`: `POST /analyze` (raw detector scan, no persistence), `GET /types`, `GET /history` (SQLAlchemy).
   - `dashboard.py`: `GET /api/v1/dashboard` aggregates session totals, active count, protection status, and latest 10 audit logs. *(Uses SQLAlchemy.)*
   - `audit.py`: `GET /api/v1/audit`, `GET /{id}` (SQLAlchemy), `GET /atlas` (MongoDB).
   - `ai.py`: `POST /process` runs input protection, blocks if `safe_for_ai` is False, calls `AIGateway.generate_response()`, runs output protection, saves sanitized summary to SQLite and MongoDB `ai_memory`; `GET /memory/atlas` queries MongoDB.
   - `outputs.py`: `GET /{session_id}/transcript`, `GET /{session_id}/summary` (SQLAlchemy).
   - `main.py`: `GET /api/v1/health` endpoint and router registration.
3. **MongoDB Async Helper (`backend/app/db/mongodb.py`):**
   - Initializes `AsyncIOMotorClient`, pings MongoDB, connects to `memshield_vault`, creates indexes on `audit_logs` and `ai_memory`, and provides async save/query functions with SHA-256 hash generation for audit logs.
4. **Automated Unit/API Test Files (`backend/app/tests/`):**
   - `test_core.py`: Tests `RegexDetector`, `KeywordDetector`, `MaskingEngine.resolve_overlaps`, and `ProtectionPipeline` golden rule.
   - `test_api.py`: Tests `/health` and register → `/me` → create/start session → sanitize email → dashboard stats using a SQLite test DB. *(Must be rewritten for MongoDB.)*
5. **Frontend Dashboard Shell (`apps/web/`):**
   - Navigation sidebar, top header, theme switcher (4 themes: `cyber`, `light`, `indigo`, `emerald`), data flow banner, auth modal, and 8 tab views (`OverviewTab`, `ProtectionPlaygroundTab`, `MemoryShieldTab`, `PoliciesTab`, `SessionsTab`, `AuditLogsTab`, `IntegrationsTab`, `SettingsTab`).
   - Audit log client-side search, action filter, JSON inspect modal, and CSV export (`AuditLogsTab.tsx`).
   - Playground UI supporting raw sanitization and AI prompt testing modes, preset scenarios, and token badge rendering (`ProtectionPlaygroundTab.tsx`).
   - Vercel SPA routing config (`apps/web/vercel.json`).

---

## D. Partially Implemented Features

Features that exist in code but are incomplete, broken, or disconnected:

1. **MongoDB Integration (`backend/app/db/mongodb.py`):**
   - Only stores `audit_logs` and `ai_memory`. Does not store users, settings, policies, sessions, detection events, sanitized content, or destination routing logs.
   - Silently degrades to `None` / `[]` when `MONGODB_URI` is missing or connection fails.
   - `main.py` imports `mongo_db` by value (`from app.db.mongodb import ..., mongo_db`), so `/api/v1/health` always sees the initial `None` value even after `connect_to_mongo()` succeeds — it will never report `"connected"`.
   - `GET /api/v1/audit/atlas` and `GET /api/v1/ai/memory/atlas` do **not** filter by `current_user.id` (cross-user data leak).
   - `routes/protection.py` only logs `MASK` and `BLOCK` to MongoDB `audit_logs` — `ALLOW` decisions are not logged.
   - `routes/ai.py` returns `"memory_persisted": True` even when `mongo_db` is `None`.
2. **AI Gateway (`backend/app/integrations/ai/gateway.py`):**
   - Calls OpenAI REST API if `AI_PROVIDER == "openai"` and `AI_API_KEY` is set; otherwise silently falls back to a mock string. Errors are swallowed with `except Exception: pass`, so callers cannot distinguish real AI output from mock fallback.
   - Uses synchronous `requests.post()` inside an `async def` route (`routes/ai.py`), blocking the FastAPI event loop.
   - Mock response still states "PAN, and Aadhaar numbers" rather than destination-aware MemShield-UPI wording.
3. **PDF Export (`backend/app/api/routes/outputs.py`):**
   - Hand-crafts raw PDF bytes without a font/resource dictionary and uses hardcoded `xref` byte offsets (`0000000058`, `0000000115`, `0000000212`, `startxref 310`), which will produce an invalid/corrupted PDF in standard readers when content lengths vary.
   - Frontend fallback generates a `.txt` report with a randomly generated fake SHA-256 string (`services/api.ts`).
4. **Speech Transcription (`backend/app/api/routes/speech.py`):**
   - Only validates file extension and returns a hardcoded mock string containing a fake password and email. Not required for MemShield-UPI core scope.
5. **Keyword Detection (`backend/app/engine/detector/keyword.py`):**
   - `"token"` exists in `keyword_to_type` dict (line 32) but is **missing** from the regex alternation group (line 12).
   - Values shorter than 4 characters are skipped (`if len(val) < 4: continue`), which misses 3-digit CVVs and short numeric PINs/amounts.
   - `pin` and `cvv` are collapsed into `DataType.PASSWORD` instead of distinct types.
6. **Protection Pipeline Validation & Scoring (`backend/app/engine/pipeline.py`):**
   - `raw_val in safe_content` substring check can trigger false-positive `validation_failed = True` on short values (e.g., an amount like `100` or PIN `1234` appearing elsewhere in text as part of a longer number or ID).
   - `DetectionSummary` drops `risk_score`, `start`, `end`, and `detector_name`, so `routes/protection.py` line 73 hardcodes `risk_score = 0.9 if HIGHLY_CONFIDENTIAL else 0.6` instead of using `RiskScoringEngine`'s actual output.
   - Frontend `SanitizationResponse` expects `risk_score`, `start`, `end`, `value`, and `detector_name` on each detection — fields the backend does **not** return.
   - `POST /api/v1/protection/sanitize` does **not** accept a `destination` field; `pipeline.protect()` always defaults to `destination="AI"`.
7. **Frontend API Client (`apps/web/src/services/api.ts`):**
   - `login()` and `register()` throw on `!res.ok`, then immediately catch their own error and return a fake `"mock-jwt-token-sec-2026"` with `ADMIN` role.
   - Client-side fallback sanitizer only checks `password|pwd|api-key|secret|token`, `email`, and US-style `phone`.
   - `processAIPrompt()` ignores backend `prompt_masked` and `memory_persisted` and hardcodes `detections_count: 0`, `memory_written: false`, and `shield_status: "PASSED"` on any 200 response.
8. **Frontend Tabs Using Static/Mock State Instead of Backend APIs:**
   - `OverviewTab.tsx`: `entityDistribution`, `complianceStandards` (`100%`), and `"67 Stops"` are hardcoded. Uses `stats?.total_masked || 128` and `stats?.total_blocked || 14` (bug: `0` displays as `128`/`14`).
   - `PoliciesTab.tsx` / `App.tsx`: `handleApplyPreset` only updates React state; never calls backend API. Also `PoliciesTab` dropdown lacks `TOKENIZE`, `ANONYMIZE`, `PSEUDONYMIZE`.
   - `SessionsTab.tsx`: Drilldown view shows hardcoded text instead of fetching `/api/v1/outputs/{id}/transcript` and `/summary`.
   - `MemoryShieldTab.tsx`: 100% mock state (`MOCK_MEMORY_GUARD_LOGS`), toggles do nothing, attack test uses `setTimeout`, never queries `/api/v1/ai/memory/atlas`.
   - `SettingsTab.tsx`: Form inputs and "Save" button are local-only; `handleToggleGlobalProtection` in `App.tsx` does not persist to backend.
   - `AuditLogsTab.tsx`: Modal displays hardcoded `"SHA-256 Hash Verification: Valid"` regardless of whether a hash exists.
   - `IntegrationsTab.tsx`: Shows OpenAI SDK drop-in examples pointing to `/api/v1` claiming `/chat/completions` support, which does **not** exist on the backend.
   - `Header.tsx`: `latencyMs` is hardcoded to `9` in `App.tsx`.
9. **Docker & Scripts:**
   - `docker-compose.yml` references missing Dockerfiles and still configures SQLite.
   - Root `package.json` `dev:backend` command path (`backend.app.main:app`) clashes with `from app...` imports.
10. **Tailwind v4 / CSS Quirks:**
    - `apps/web/tailwind.config.js` uses v3 format while `package.json` installs Tailwind v4 (`@tailwindcss/postcss: ^4.3.3`).
    - Components use non-existent default Tailwind classes (`text-slate-350`, `bg-slate-850`, `border-slate-850`, `divide-slate-850`).
    - `index.css` light theme relies on brittle `!important` overrides of literal hex utility classes.

---

## E. Missing Features (Required for MemShield-UPI)

Features required by the project specification that are **not implemented**:

1. **MongoDB-Only Persistence Layer:** Removing SQLAlchemy/SQLite completely and storing all entities (users, settings, policies, sessions, detections, sanitized payloads, destination logs, audit logs, and optional token vault) in MongoDB.
2. **Privacy Classification Levels `PL1`–`PL4`:**
   - `PL1` – Low Sensitivity
   - `PL2` – Personal Information (`EMAIL`, `PHONE`)
   - `PL3` – Financial/Sensitive Information (`ACCOUNT_NUMBER`, `AMOUNT`)
   - `PL4` – Critical Authentication Information (`OTP`, `PIN`, `PASSWORD`)
3. **Missing Sensitive Data Detectors & Enum Types:**
   - `OTP` detection (e.g., keyword/context-based 4–6/8 digit OTPs).
   - `AMOUNT` detection (e.g., `₹`, `Rs.`, `INR`, `$`, keyword `amount`/`transfer`/`pay`/`send` + numeric value).
   - Distinct `PIN` type (separated from `PASSWORD`, supporting 4–6 digit UPI/ATM PINs).
   - Standalone `ACCOUNT_NUMBER` regex (in addition to keyword detection, with overlap/priority handling against `PHONE` and `AADHAAR`).
   - *(Optional bonus for UPI framing)*: `UPI_ID` / VPA detection (e.g., `name@upi`, `user@okaxis`).
4. **Destination-Aware Policy Engine:**
   - Policies keyed by `(data_type, destination)` for all three destinations: **Bank**, **AI**, and **Analytics**.
   - Exact demonstration policy matrix:

   | Data Type | Privacy Level | Bank | AI | Analytics |
   | :--- | :--- | :--- | :--- | :--- |
   | Email | PL2 | MASK | MASK | ANONYMIZE |
   | Phone | PL2 | MASK | MASK | ANONYMIZE |
   | Account Number | PL3 | TOKENIZE | MASK | ANONYMIZE |
   | Amount | PL3 | ALLOW | ALLOW | ANONYMIZE |
   | OTP | PL4 | BLOCK | BLOCK | BLOCK |
   | PIN | PL4 | BLOCK | BLOCK | BLOCK |
   | Password | PL4 | BLOCK | BLOCK | BLOCK |

   - Policy seeding/defaults in MongoDB for demonstration rules (clearly labeled as academic demo rules, not official banking/regulatory requirements).
5. **Full Set of Protection Actions:**
   - `ALLOW` (exists)
   - `MASK` (currently only `[TYPE REDACTED]`; can optionally support partial masking like `j***@example.com` / `XXXXXX3210` for clearer Bank/AI demos)
   - `BLOCK` (exists — needs explicit destination denial handling when PL4 is present)
   - **`TOKENIZE`** *(missing)* — e.g., opaque token `TOK_ACCT_...` stored safely as a token reference (no raw secret in logs/destinations).
   - **`ANONYMIZE`** *(missing)* — irreversible generalization/removal, e.g., `[ANONYMIZED_EMAIL]`, `<AMOUNT_RANGE>` / `₹1k-5k`, or `[ANONYMIZED]`.
   - **`PSEUDONYMIZE`** *(missing)* — consistent deterministic surrogate per entity (e.g., HMAC/SHA-256 short ID like `USER_8F3A12` or `ACCT_P_91C4`).
6. **Three Simulated Local Destinations (ROUTE Step):**
   - Local simulated **Bank** destination (endpoint + in-memory/MongoDB received log showing tokenized/masked/allowed payload).
   - Local simulated **AI** destination (local mock/echo + optional OpenAI call showing masked/allowed payload; never receives PL4).
   - Local simulated **Analytics** destination (stores anonymized/aggregated event only; no personal/auth identifiers).
   - Routing decision logic: e.g., allow forwarding protected payload, or halt forwarding if `BLOCK` action occurs (or redact & flag blocked fields — clearly documented and consistent).
7. **Unified End-to-End Middleware Endpoint:**
   - A single endpoint implementing the complete pipeline:
     `INPUT → DETECT → CLASSIFY → DECIDE → PROTECT → ROUTE → AUDIT → DISPLAY`
   - Returns structured step-by-step trace so the frontend can visibly display each stage (what was detected, PL level, policy decision for chosen destination, protection applied, destination receipt/block status, audit record ID & hash).
8. **Audit Logging for All Decisions:**
   - Audit records for `ALLOW`, `MASK`, `TOKENIZE`, `ANONYMIZE`, `PSEUDONYMIZE`, and `BLOCK` events, including `destination`, `privacy_level` (`PL1`–`PL4`), `data_type`, `action`, `routing_status`, `timestamp`, `user_id`, `session_id`, and integrity hash (without raw sensitive values).
9. **Frontend Destination-Aware UI:**
   - Destination selector (`Bank`, `AI`, `Analytics`) — plus optional "Compare All 3 Destinations" view for compelling demo presentations.
   - Step-by-step visual pipeline display (`INPUT → DETECT → CLASSIFY → DECIDE → PROTECT → ROUTE → AUDIT → DISPLAY`).
   - Policy matrix view displaying `Data Type | Privacy Level (PL1–PL4) | Bank | AI | Analytics`.
   - Destination Receipts / Viewer panel showing what Bank, AI, and Analytics each actually received.
   - Clear academic disclaimer noting demonstration policies are not official banking/regulatory rules.

---

## F. Database Analysis

### Databases Currently Used

| Database | Status | Driver / Config | Location |
| :--- | :--- | :--- | :--- |
| **SQLite** | **Active Primary DB** *(must remove)* | SQLAlchemy (`DATABASE_URL=sqlite:///./memshield.db`) | `backend/app/db/session.py`, `backend/app/models/models.py`, `docker-compose.yml`, `.env.example`, `backend/app/tests/test_api.py` (`sqlite:///./test.db`) |
| **PostgreSQL** | **Optional Configured / Commented** *(must remove)* | Mentioned as alternative `DATABASE_URL` in `.env.example`, `backend/app/main.py`, `README.md` | `.env.example` line 19, `backend/app/main.py` line 25, `README.md` |
| **MongoDB** | **Active Secondary Optional Vault** *(keep & make sole DB)* | Motor async (`AsyncIOMotorClient`) + PyMongo (`MONGODB_URI`, DB name `memshield_vault`) | `backend/app/db/mongodb.py`, `backend/app/core/config.py`, `.env.example` |
| Supabase / Firebase | Not used | None found anywhere in repo | — |

### Where SQLAlchemy Is Used

- `backend/requirements.txt`: `sqlalchemy>=2.0.0`
- `backend/app/db/session.py`: Defines `engine`, `SessionLocal`, `Base`, and `get_db()`.
- `backend/app/models/models.py`: Defines 7 SQLAlchemy ORM models:
  - `User` (`users`)
  - `Setting` (`settings`)
  - `Policy` (`policies`)
  - `Session` (`sessions`)
  - `DetectionEvent` (`detection_events`)
  - `SanitizedContent` (`sanitized_contents`)
  - `AuditLog` (`audit_logs`)
- `backend/app/main.py`: Runs `Base.metadata.create_all(bind=engine)` at import time and executes `SELECT 1` in `/api/v1/health`.
- `backend/app/api/deps.py`: Queries `User` via SQLAlchemy `Session`.
- `backend/app/api/routes/`: **All 10 route files** import `get_db` / `sqlalchemy.orm.Session`:
  1. `auth.py` — reads/writes `User`, `Setting`
  2. `policies.py` — full CRUD on `Policy`
  3. `sessions.py` — full CRUD/lifecycle on `Session` and writes `AuditLog` on stop
  4. `protection.py` — reads `Session` and `Policy`; writes `DetectionEvent`, `SanitizedContent`, `AuditLog`; updates `Session` counters
  5. `detection.py` — reads `DetectionEvent` joined with `Session`
  6. `dashboard.py` — aggregates `Session`, reads `Setting` and `AuditLog`
  7. `audit.py` — reads `AuditLog`
  8. `ai.py` — reads `Session`; writes `SanitizedContent`
  9. `outputs.py` — reads `Session` and `SanitizedContent`
  10. `speech.py` — injects `db: DbSession = Depends(get_db)` (unused)
- `backend/app/tests/test_api.py`: Creates SQLite engine (`sqlite:///./test.db`) and overrides `get_db`.

### Where MongoDB Is Used

- `backend/app/db/mongodb.py`: Manages global `mongo_client` and `mongo_db` (`memshield_vault`), with collections `audit_logs` and `ai_memory`.
- `backend/app/main.py`: Calls `connect_to_mongo()` and `close_mongo_connection()` inside FastAPI `lifespan`; checks `mongo_db` in `/api/v1/health` *(bug: stale imported binding)*.
- `backend/app/api/routes/protection.py`: Writes to `audit_logs` (for `MASK`/`BLOCK` only) and `ai_memory`.
- `backend/app/api/routes/audit.py`: Reads `audit_logs` via `GET /api/v1/audit/atlas` *(also has unused stale `mongo_db` import)*.
- `backend/app/api/routes/ai.py`: Writes to `ai_memory` in `POST /process`; reads `ai_memory` via `GET /api/v1/ai/memory/atlas`.

### Required Changes to Make MongoDB the Only Database

1. **Remove SQLAlchemy & SQLite/PostgreSQL references:**
   - Remove `sqlalchemy>=2.0.0` from `backend/requirements.txt`.
   - Delete `backend/app/db/session.py` and `backend/app/models/models.py` (during implementation phase, not now).
   - Remove `DATABASE_URL` from `backend/app/core/config.py`, `.env.example`, and `docker-compose.yml` (add optional local MongoDB service to `docker-compose.yml` when Dockerfiles are added).
   - Remove `Base.metadata.create_all(bind=engine)` and `SELECT 1` health check from `backend/app/main.py`.
2. **Design Simple MongoDB Collections (via Motor):**
   - `users`: `_id`/UUID `id`, `name`, `email` (unique index), `password_hash`, `role`, `created_at`, `updated_at`, `last_login`
   - `settings`: `user_id` (unique index), `protection_enabled`, `detection_mode`, `processing_mode`, `notification_enabled`, `updated_at`
   - `policies`: `id`, `owner_id` (or `scope: "DEFAULT"`), `data_type`, `privacy_level` (`PL1`–`PL4`), `destination` (`BANK` | `AI` | `ANALYTICS`), `action` (`ALLOW` | `MASK` | `TOKENIZE` | `ANONYMIZE` | `PSEUDONYMIZE` | `BLOCK`), `enabled`, `updated_at`
   - `sessions`: `id`, `user_id`, `source`, `status`, `started_at`, `ended_at`, `total_detected`, `total_masked`, `total_tokenized`, `total_anonymized`, `total_pseudonymized`, `total_blocked`
   - `detection_events`: `id`, `session_id`, `user_id`, `destination`, `data_type`, `privacy_level`, `confidence`, `risk_score`, `action`, `source`, `created_at`
   - `sanitized_contents`: `id`, `session_id`, `user_id`, `destination`, `content`, `content_type`, `created_at`
   - `destination_deliveries` *(new, simple simulator log)*: `id`, `session_id`, `user_id`, `destination`, `status` (`FORWARDED` | `BLOCKED`), `payload`, `applied_actions`, `timestamp`
   - `token_vault` *(optional for reversible demo tokenization)*: `token`, `session_id`, `data_type`, `hashed_value` (or encrypted ref — avoid storing raw secrets in plaintext)
   - `audit_logs`: existing collection extended with `privacy_level`, `destination`, `routing_status`, `user_id` index, and proper hash chaining or full-payload SHA-256.
   - `ai_memory` *(optional, kept if retaining AI Memory tab)*: add `user_id` filter for isolation.
3. **Fix MongoDB Connection Pattern:**
   - Replace module-level value imports (`from app.db.mongodb import mongo_db`) with a getter helper `get_mongo_db()` so all routes and `/health` see the live database handle.
   - Make `MONGODB_DB_NAME` configurable in `config.py` (default `memshield_upi`), supporting both MongoDB Atlas (`mongodb+srv://...`) and local MongoDB (`mongodb://localhost:27017`).
   - Stop silently succeeding with fake data when MongoDB is unavailable — return a clear `503 Service Unavailable` or health error status instead.
4. **Convert Routes & `deps.py` to `async def`:**
   - Refactor `api/deps.py` and all routes to `await` Motor queries and remove `Depends(get_db)`.
   - Add `user_id` scoping to every MongoDB query including audit logs and AI memory.
5. **Update Tests:**
   - Update `backend/app/tests/test_api.py` to test against a dedicated MongoDB test database (or `mongomock-motor` / local MongoDB test DB) instead of `sqlite:///./test.db`.

---

## G. Architecture Changes

### Current Flow vs. Target Flow

**Current Flow:**
```text
User/Client → FastAPI (SQLite + optional MongoDB) → Detect → Old Sensitivity (INTERNAL/CONFIDENTIAL/HIGHLY_CONFIDENTIAL) → Static Policy (ALLOW/MASK/BLOCK) → Placeholder Redact/Block → AI Gateway (mock/OpenAI) → Dual Audit
```

**Target MemShield-UPI Flow:**
```text
INPUT → DETECT → CLASSIFY → DECIDE → PROTECT → ROUTE → AUDIT → DISPLAY
```

### Stage-by-Stage Architecture Mapping

| Stage | Current State | Required Simple Change |
| :--- | :--- | :--- |
| **1. INPUT** | `content`, `session_id`, `source` | Add `destination` (`BANK` \| `AI` \| `ANALYTICS`, or `"ALL"` compare mode) and optional `content_type`. |
| **2. DETECT** | `RegexDetector` + `KeywordDetector` (missing OTP, Amount, distinct PIN, standalone Account Number) | Extend `DataType` enum and detectors cleanly; add overlap priority (e.g., `BANK_ACCOUNT`/`AADHAAR` vs `PHONE`, `PIN`/`OTP` context). |
| **3. CLASSIFY** | `INTERNAL` / `CONFIDENTIAL` / `HIGHLY_CONFIDENTIAL` | Replace with `PrivacyLevel` enum: `PL1`, `PL2`, `PL3`, `PL4` with clear mapping rules. |
| **4. DECIDE** | Single action per `DataType`, ignores destination | Update `PolicyEngine.evaluate(data_type, destination, custom_policies)` using the 3-destination matrix (Bank, AI, Analytics). |
| **5. PROTECT** | `[TYPE REDACTED]` or `[TYPE BLOCKED]` only | Expand `MaskingEngine` into a clean `ProtectionEngine` supporting `ALLOW`, `MASK`, `TOKENIZE`, `ANONYMIZE`, `PSEUDONYMIZE`, `BLOCK`. |
| **6. ROUTE** | Only `AIGateway` exists | Create `backend/app/destinations/` with 3 lightweight local simulators: `bank_simulator.py`, `ai_simulator.py` (wrapping existing `AIGateway`), and `analytics_simulator.py`. Do **not** forward PL4/blocked payloads to destinations. |
| **7. AUDIT** | Split across SQLite and MongoDB; skips `ALLOW`; missing `user_id` filter on `/atlas` | Single MongoDB `audit_logs` collection recording every decision (`ALLOW`/`MASK`/`TOKENIZE`/`ANONYMIZE`/`PSEUDONYMIZE`/`BLOCK`), destination, PL level, routing status, and integrity hash without raw sensitive values. |
| **8. DISPLAY** | Generic AI dashboard with mocked tabs and no destination view | Adapt existing React UI to show destination selector, stage-by-stage trace, PL1–PL4 badges, policy matrix, destination receipts, and live MongoDB audit logs. |

```text
[React Frontend (apps/web)]
        │  POST /api/v1/protection/process  (input + destination)
        ▼
[FastAPI Middleware (backend/app)]
  1. Normalize Input
  2. Regex & Rule Detectors (Email, Phone, Account No., Amount, OTP, PIN, Password)
  3. PL1–PL4 Classifier
  4. Destination-Aware Policy Engine (Bank | AI | Analytics)
  5. Protection Engine (ALLOW | MASK | TOKENIZE | ANONYMIZE | PSEUDONYMIZE | BLOCK)
  6. Destination Router ──┬──▶ Local Bank Simulator (stores receipt in MongoDB)
                          ├──▶ Local AI Simulator (stores receipt in MongoDB)
                          └──▶ Local Analytics Simulator (stores receipt in MongoDB)
  7. Audit Logger ──────────▶ MongoDB `audit_logs` (no raw secrets)
        │
        ▼  Structured JSON pipeline trace
[React UI displays every stage + destination output + audit log]
```

---

## H. Frontend Changes

**Design Principle:** Preserve the existing visual layout, sidebar, header, theme engine, and component structure. Do **not** rebuild the UI unnecessarily.

| Existing File | Action | Recommended Change |
| :--- | :--- | :--- |
| `index.html` | **Modify** | Update `<title>` and meta description to **MemShield-UPI \| Destination-Aware Privacy Protection Middleware**. |
| `src/App.tsx` | **Modify** | Remove hardcoded auto-login (`"demo-token"`, fake `ADMIN` user). Wire real auth state (or explicit demo login button clearly labeled). Persist global protection toggle and policy preset updates via API. Stop hardcoding `latencyMs={9}`. |
| `src/types/index.ts` | **Modify** | Align types with backend: add `PrivacyLevel` (`"PL1" \| "PL2" \| "PL3" \| "PL4"`), `Destination` (`"BANK" \| "AI" \| "ANALYTICS"`), expand `PolicyAction` (`ALLOW`, `MASK`, `TOKENIZE`, `ANONYMIZE`, `PSEUDONYMIZE`, `BLOCK`), add `OTP`, `PIN`, `AMOUNT`, `ACCOUNT_NUMBER`, and add pipeline trace & destination receipt interfaces. Replace `STRICTLY_CONFIDENTIAL` mismatch. |
| `src/services/api.ts` | **Modify** | Stop swallowing backend errors in `login()`/`register()` and stop silently substituting mock data for failed API calls (show honest error/offline banner instead). Add API methods for destination-aware processing, compare-all-3 destinations, destination delivery logs, settings persistence, and MongoDB health status. Remove hardcoded client-side fake sanitizer as silent fallback. |
| `src/data/mockData.ts` | **Modify** | Replace generic AI/HIPAA/SOC2 demo fixtures with MemShield-UPI demonstration scenarios (UPI payment with Email/Phone/Account/Amount, OTP/PIN leak test, AI support query, Analytics event) and clearly label as demo scenarios. |
| `src/components/Sidebar.tsx` | **Modify (light)** | Update branding to `MemShield-UPI` and subtitle to `Destination-Aware Middleware`. Keep navigation structure; consider renaming/repurposing `Memory Shield` tab to `Destinations` (Bank / AI / Analytics receipts). |
| `src/components/Header.tsx` | **Modify (light)** | Update tab labels for `Destinations` and live middleware badge; display real MongoDB status/latency from API. |
| `src/components/DataFlowBanner.tsx` | **Modify (light)** | Update pipeline diagram text to show `INPUT → DETECT → CLASSIFY (PL1–PL4) → DECIDE → PROTECT → Bank / AI / Analytics`. |
| `src/components/AuthModal.tsx` | **Modify (light)** | Remove pre-filled hardcoded admin credentials; update branding copy to MemShield-UPI. Keep clean Login/Register flow. |
| `src/components/ThemeSelector.tsx` | **Retain** | Works as a standalone theme toggle; no domain changes needed. |
| `src/components/tabs/OverviewTab.tsx` | **Modify** | Fix `\|\| 128` and `\|\| 14` falsy-zero bugs. Replace hardcoded `entityDistribution`, `"67 Stops"`, and `"100%"` compliance claims with real backend metrics (detections by PL level & destination, forwarded vs blocked counts). |
| `src/components/tabs/ProtectionPlaygroundTab.tsx` | **Modify (primary)** | Add destination selector (`Bank`, `AI`, `Analytics`, optional `Compare All 3`). Show clear stage-by-stage results (`DETECT → CLASSIFY → DECIDE → PROTECT → ROUTE → AUDIT`). Highlight `MASK`, `TOKENIZE`, `ANONYMIZE`, `PSEUDONYMIZE`, `ALLOW`, and `BLOCK` badges properly. Fix detection detail fields (`risk_score`, `detector_name`). |
| `src/components/tabs/PoliciesTab.tsx` | **Modify** | Display the destination-aware policy matrix (`Data Type \| Privacy Level \| Bank \| AI \| Analytics`) with editable dropdowns supporting all 6 actions. Persist changes to backend. Add academic demo disclaimer banner. |
| `src/components/tabs/SessionsTab.tsx` | **Modify** | Replace hardcoded drilldown transcript/AI log text with real API data (`/api/v1/outputs/{id}/...` or session details endpoint). Keep session list and create/stop flow. |
| `src/components/tabs/AuditLogsTab.tsx` | **Modify** | Add `Destination` and `Privacy Level (PL1–PL4)` columns and filters. Only display `"SHA-256 Hash: Present"` when `log.sha256_hash` actually exists (avoid hardcoded `"Valid"`). Escape CSV fields properly. |
| `src/components/tabs/SettingsTab.tsx` | **Modify** | Connect controls (protection toggle, detection mode, AI mode) to MongoDB backend settings API; show MongoDB connection status instead of fake retention dropdown. |
| `src/components/tabs/MemoryShieldTab.tsx` | **Rename / Repurpose** | Repurpose into **`DestinationsTab.tsx`** showing the 3 simulated destinations (`Bank`, `AI`, `Analytics`) and the exact protected payloads each actually received (from MongoDB `destination_deliveries`). *(Keep AI Memory view optional only if desired.)* |
| `src/components/tabs/IntegrationsTab.tsx` | **Modify or Trim** | Replace inaccurate OpenAI `/chat/completions` drop-in snippet with accurate MemShield-UPI REST API examples (`POST /api/v1/protection/sanitize`, `POST /api/v1/protection/process`, etc.). |
| `src/index.css` & `tailwind.config.js` | **Retain / Minor cleanup** | Keep existing styles for stability; optionally replace non-standard `slate-350`/`slate-850` classes when touching affected components. |

---

## I. Backend Changes

### Files to Modify

| File | Required Changes |
| :--- | :--- |
| `backend/requirements.txt` | Remove `sqlalchemy>=2.0.0` (and unused `passlib[bcrypt]`). Keep `motor`, `pymongo`, `dnspython`, `fastapi`, `uvicorn`, `pydantic`, `pydantic-settings`, `python-jose`, `bcrypt`, `requests` (or replace with `httpx` for async AI call if needed), `pytest`. |
| `backend/app/core/config.py` | Remove `DATABASE_URL`. Add `MONGODB_DB_NAME` (default `"memshield_upi"`). Require strong `JWT_SECRET` in non-dev mode (warn/error on default). Restrict default `CORS_ORIGINS` sensibly. |
| `backend/app/core/security.py` | Keep `bcrypt` + JWT helpers; optionally add password strength validation helper and token expiry checks cleanly. |
| `backend/app/db/mongodb.py` | Make MongoDB the sole database layer: expose `get_mongo_db()` getter, create indexes for all collections (`users`, `settings`, `policies`, `sessions`, `detection_events`, `sanitized_contents`, `destination_deliveries`, `audit_logs`), add seed function for default destination-aware policies, fix SHA-256 hash payload to include all relevant fields, and log connection failures without leaking secrets. |
| `backend/app/schemas/enums.py` | Add `PrivacyLevel` (`PL1`, `PL2`, `PL3`, `PL4`), `Destination` (`BANK`, `AI`, `ANALYTICS`), expand `PolicyAction` (`ALLOW`, `MASK`, `TOKENIZE`, `ANONYMIZE`, `PSEUDONYMIZE`, `BLOCK`), and add `OTP`, `PIN`, `AMOUNT`, `ACCOUNT_NUMBER` (keep existing useful types like `EMAIL`, `PHONE`, `PASSWORD`, `AADHAAR`, `PAN`, `CREDIT_CARD`). |
| `backend/app/schemas/protection.py` | Extend `DetectionSummary` to include `privacy_level`, `risk_score`, `start`, `end`, `detector_name`, `protected_preview` (never raw value for sensitive logs/API if unwanted). Extend `ProtectionResult` with `destination`, `routing_status`, `destination_response`, `audit_id`, `validation_passed`, `latency_ms`, and stage trace. Replace deprecated `datetime.utcnow` with `datetime.now(timezone.utc)`. |
| `backend/app/schemas/db_schemas.py` | Add `privacy_level` and `destination` fields to `Policy*`, `DetectionEventResponse`, `AuditLogResponse`, `DashboardStats` (add breakdown by `PL` level and `destination`). Add `SettingResponse`/`SettingUpdate` API schemas. Remove SQLAlchemy `from_attributes` assumptions where plain dicts are returned. |
| `backend/app/engine/detector/regex.py` | Add patterns for `AMOUNT` (currency symbols/keywords + number) and standalone `ACCOUNT_NUMBER` (9–18 digits with context or carefully scoped rules so it does not falsely swallow phone numbers). |
| `backend/app/engine/detector/keyword.py` | Add `otp` detection, separate `pin` from `PASSWORD`, fix missing `"token"` in regex group, lower min length carefully for numeric `pin`/`otp`/`cvv`/`amount` context (without matching arbitrary 1-char noise). |
| `backend/app/engine/classifier/classifier.py` | Update `EntityClassifier` to return `PL1`, `PL2`, `PL3`, or `PL4` per project table (`EMAIL`/`PHONE` → `PL2`, `ACCOUNT_NUMBER`/`AMOUNT` → `PL3`, `OTP`/`PIN`/`PASSWORD` → `PL4`). |
| `backend/app/engine/policy/policy.py` | Implement destination-aware `DEFAULT_POLICY_MATRIX` keyed by `(DataType, Destination)` matching Section 4 of requirements exactly. Update `evaluate(data_type, destination, custom_policies)`. |
| `backend/app/engine/masking/masking.py` | Extend to implement all 6 actions cleanly: `ALLOW`, `MASK`, `TOKENIZE`, `ANONYMIZE`, `PSEUDONYMIZE`, `BLOCK`. Keep overlap resolution. |
| `backend/app/engine/pipeline.py` | Accept `destination`, attach `privacy_level`, record stage-by-stage details, fix substring-based fail-closed check (check span replacement / exact unmasked occurrences properly instead of naive `raw_val in safe_content`), expose `risk_score` and `detector_name`. |
| `backend/app/integrations/ai/gateway.py` | Make mock vs real OpenAI behavior explicit (return metadata indicating `mode: "mock"` or `"openai"` and do not silently swallow errors without reporting fallback). Use clean timeout handling. |
| `backend/app/main.py` | Remove SQLAlchemy imports/`create_all`/`SELECT 1`. Use `get_mongo_db()` in `/api/v1/health` so status accurately reflects MongoDB ping/connection. Seed default policy matrix on startup (if empty). Fix CORS configuration. Register new `destinations` and `settings` routers. |
| `backend/app/api/deps.py` | Convert `get_current_user` to `async def` querying MongoDB `users` collection. |
| `backend/app/api/routes/auth.py` | Convert to MongoDB `users` & `settings`. Clean up form+JSON login handling. Enforce basic password length validation. |
| `backend/app/api/routes/policies.py` | Convert to MongoDB `policies` with `destination` and `privacy_level` support; add endpoint to load/reset default demo matrix. |
| `backend/app/api/routes/sessions.py` | Convert to MongoDB `sessions` and `audit_logs`. Track counts for all protection actions. |
| `backend/app/api/routes/protection.py` | Convert to MongoDB. Accept `destination` (`BANK`, `AI`, `ANALYTICS`) in request. Execute full `INPUT → DETECT → CLASSIFY → DECIDE → PROTECT → ROUTE → AUDIT` pipeline, log **all** decisions (including `ALLOW`), return full structured trace, and add optional `POST /compare` endpoint for testing all 3 destinations side by side. |
| `backend/app/api/routes/detection.py` | Convert `GET /history` to MongoDB. Update `GET /types` to include PL mapping. Require auth or explicitly mark public metadata. |
| `backend/app/api/routes/dashboard.py` | Convert aggregations to MongoDB (totals by action, PL level, destination, active sessions, recent audit events). |
| `backend/app/api/routes/audit.py` | Remove SQLAlchemy query and stale `mongo_db` import. Unify on single MongoDB `audit_logs` collection with **strict `user_id` filtering** and optional filters (`destination`, `privacy_level`, `action`, `session_id`). |
| `backend/app/api/routes/ai.py` | Convert to MongoDB, add `user_id` filter to `GET /memory/atlas`, fix hardcoded `memory_persisted: True`, avoid blocking event loop on HTTP calls. |
| `backend/app/api/routes/outputs.py` | Convert to MongoDB. Replace broken hand-crafted PDF bytes with a valid text/JSON/CSV report export (or lightweight PDF library like `reportlab`/`fpdf2` if PDF is desired). |
| `backend/app/api/routes/speech.py` | Remove unused SQLAlchemy `db` dependency; keep marked clearly as optional mock endpoint (or remove if out of scope). |
| `backend/app/tests/test_core.py` | Add unit tests for `OTP`, `PIN`, `AMOUNT`, `ACCOUNT_NUMBER`, `PL1–PL4` classification, destination-aware policy matrix (Bank/AI/Analytics), and `MASK`/`TOKENIZE`/`ANONYMIZE`/`PSEUDONYMIZE`/`BLOCK`. |
| `backend/app/tests/test_api.py` | Migrate off SQLite (`sqlite:///./test.db`) to MongoDB test DB and test full end-to-end routing + audit + tenant isolation. |

### New Modules / Files to Create (During Implementation)

- `backend/app/destinations/__init__.py`
- `backend/app/destinations/bank.py` — Simulated local Bank receiver (records permitted/tokenized/masked payload in `destination_deliveries`, rejects PL4).
- `backend/app/destinations/ai.py` — Simulated local AI receiver (wraps `AIGateway`, records masked/allowed payload in `destination_deliveries`, rejects PL4).
- `backend/app/destinations/analytics.py` — Simulated local Analytics receiver (records anonymized payload only in `destination_deliveries`, rejects PL4).
- `backend/app/destinations/router.py` — Simple dispatcher mapping `Destination` → simulator.
- `backend/app/api/routes/destinations.py` — `GET /api/v1/destinations/logs` (filtered by `user_id` and optional `destination`) and `DELETE` / clear demo logs endpoint.
- `backend/app/api/routes/settings.py` — `GET /api/v1/settings` and `PUT /api/v1/settings` persisted in MongoDB.

### Files to Remove (Only After Approval in Refactor Phase)

- `backend/app/db/session.py` (SQLAlchemy engine/session)
- `backend/app/models/models.py` (SQLAlchemy ORM models)

---

## J. Security Issues

1. **Hardcoded Weak Default JWT Secret (`backend/app/core/config.py:11`, `.env.example:13`):**  
   `JWT_SECRET` defaults to `"super-secure-default-change-me-in-production-123456"`. Anyone knowing this default can forge valid tokens, including `ADMIN` tokens.
2. **Demo Authentication Bypass & Auto-Login (`apps/web/src/App.tsx:48–55`, `services/api.ts:34–89`, `AuthModal.tsx:13–14`):**  
   - `App.tsx` auto-sets `token = "demo-token"` and `user.role = "ADMIN"` on load, skipping login completely.
   - `api.login()` and `api.register()` catch their own thrown HTTP error on invalid credentials and return `"mock-jwt-token-sec-2026"` with `ADMIN` role — invalid passwords appear to succeed.
   - `AuthModal.tsx` pre-fills hardcoded credentials (`security@memshield.ai` / `EnterprisePass123!`).
3. **Permissive CORS with Credentials (`backend/app/main.py:53–59`):**  
   Whenever `APP_ENV != "production"` (the default), `allow_origins=["*"]` is paired with `allow_credentials=True`. This should be restricted to explicit localhost/Vercel origins.
4. **Missing User/Tenant Isolation on MongoDB Endpoints (`backend/app/api/routes/audit.py:22–31`, `ai.py:92–101`):**  
   `GET /api/v1/audit/atlas` and `GET /api/v1/ai/memory/atlas` do not filter by `current_user.id`. Any authenticated user can view other users' audit logs and AI memory records.
5. **Sensitive Data Exposure Gaps in Current Detectors:**  
   - `OTP`, standalone `AMOUNT`, and standalone `ACCOUNT_NUMBER` are not detected at all.
   - `KeywordDetector` skips values shorter than 4 characters (misses 3-digit CVVs / short PINs).
   - `apps/web/src/services/api.ts` client-side fallback pushes raw secret `value: match[1]` into the returned `detections` array in frontend state.
6. **Weak/Incomplete Audit Integrity Hash (`backend/app/db/mongodb.py:72–73`):**  
   The SHA-256 hash covers only `event_type:action:data_type:session_id:ts`. It omits `user_id`, `risk_level`, `metadata`, and `ip_address`, and is not hash-chained to the previous record. Meanwhile, `AuditLogsTab.tsx` hardcodes `"SHA-256 Hash Verification: Valid"` without actually verifying anything.
7. **Token Storage & Stateless Logout (`apps/web/src/App.tsx`, `backend/app/api/routes/auth.py:118–120`):**  
   JWTs are stored in `localStorage` (accessible to XSS), and `POST /logout` does not revoke tokens. *(Acceptable to note with basic hygiene for a college mini project — e.g., short token expiry and no `innerHTML` usage.)*
8. **No Password Validation or Rate Limiting (`backend/app/schemas/db_schemas.py:10`, `routes/auth.py`):**  
   `UserCreate.password: str` accepts empty or trivial passwords; login/register have no rate limiting.
9. **Potential Information Leakage & Silent Failure Masking:**  
   - `backend/app/db/mongodb.py:42` logs raw exception string `str(e)` on connection failure.
   - `backend/app/api/routes/protection.py` and `services/api.ts` swallow errors silently and fall back to mock data, masking real security engine failures (violating the fail-closed principle!).
   - `AuditLogsTab.tsx` CSV export does not escape quotes, commas, or spreadsheet formula prefixes (`=`, `+`, `-`, `@`).
   - `backend/app/api/routes/speech.py` accepts file uploads without size limits and returns a mock string containing hardcoded credentials.
10. **Debug Default & Broad Test/Config Exposure:**  
    `APP_DEBUG: bool = True` and `APP_ENV: str = "development"` are defaults in `config.py`. `test_api.py` comments say "in-memory SQLite" but write a persistent `test.db` file to disk. `docker-compose.yml` has broken Dockerfile paths and defaults to SQLite.

---

## K. Final Development Roadmap (B.Tech Mini Project)

A simple, maintainable, phase-by-phase plan keeping changes minimal and easy to explain during a viva/demo.

### Phase 1: MongoDB-Only Foundation & Cleanup
- **Objective:** Remove SQLAlchemy/SQLite completely and make MongoDB (Atlas or local) the single database for the entire backend.
- **Files to Modify:** `backend/requirements.txt`, `backend/app/core/config.py`, `backend/app/db/mongodb.py`, `backend/app/main.py`, `backend/app/api/deps.py`, `backend/app/api/routes/auth.py`, `policies.py`, `sessions.py`, `detection.py`, `dashboard.py`, `audit.py`, `ai.py`, `outputs.py`, `speech.py`, `backend/app/schemas/db_schemas.py`, `.env.example`, `package.json` (`dev:backend` script).
- **Files to Create:** `backend/app/api/routes/settings.py` (simple persisted settings CRUD).
- **Files to Remove:** `backend/app/db/session.py`, `backend/app/models/models.py`.
- **Expected Output:** Backend starts cleanly using MongoDB only; `/api/v1/health` accurately reports `"connected"` when MongoDB is reachable; user auth, settings, policies, sessions, and audit logs persist in MongoDB with `user_id` isolation.
- **Testing Requirements:** Verify startup against local MongoDB or Atlas; test register/login/me; verify cross-user isolation on audit/sessions/policies; verify `/api/v1/health` reports disconnected/unhealthy cleanly if MongoDB is stopped.

### Phase 2: Detection & PL1–PL4 Classification Engine
- **Objective:** Upgrade regex/keyword detection for all MemShield-UPI data types and replace old sensitivity names with `PL1`–`PL4`.
- **Files to Modify:** `backend/app/schemas/enums.py`, `backend/app/schemas/protection.py`, `backend/app/engine/detector/regex.py`, `backend/app/engine/detector/keyword.py`, `backend/app/engine/classifier/classifier.py`, `backend/app/engine/pipeline.py`, `backend/app/tests/test_core.py`.
- **Files to Create:** None required (optional `backend/app/engine/detector/upi.py` only if keeping files extra modular).
- **Expected Output:** Accurate detection and classification of `Email` (PL2), `Phone` (PL2), `Account Number` (PL3), `Amount` (PL3), `OTP` (PL4), `PIN` (PL4), and `Password` (PL4), with overlap conflicts resolved cleanly (e.g., phone vs account number).
- **Testing Requirements:** Unit tests for each data type (positive & negative cases), multi-entity mixed sentences, Indian formats (`+91`, `₹`/`Rs.`), and verifying `PL1`–`PL4` output.

### Phase 3: Destination-Aware Policy & Protection Engine
- **Objective:** Implement the Bank / AI / Analytics demonstration policy matrix and all 6 protection methods (`ALLOW`, `MASK`, `TOKENIZE`, `ANONYMIZE`, `PSEUDONYMIZE`, `BLOCK`).
- **Files to Modify:** `backend/app/engine/policy/policy.py`, `backend/app/engine/masking/masking.py`, `backend/app/engine/pipeline.py`, `backend/app/db/mongodb.py` (seed default policy matrix), `backend/app/api/routes/policies.py`, `backend/app/tests/test_core.py`.
- **Files to Create:** None required (or split `protection.py` helpers inside `backend/app/engine/masking/` if preferred for readability).
- **Expected Output:** Calling the pipeline with the same input produces exact destination-specific output matching the demonstration policy table for `Bank`, `AI`, and `Analytics`, and fails closed if any PL4 item is detected or an engine error occurs.
- **Testing Requirements:** Unit tests verifying every cell of the 7 × 3 policy matrix (`Email`, `Phone`, `Account Number`, `Amount`, `OTP`, `PIN`, `Password` × `Bank`, `AI`, `Analytics`), consistency of `PSEUDONYMIZE`, irreversibility of `ANONYMIZE`, token format of `TOKENIZE`, and zero raw sensitive substrings remaining in output.

### Phase 4: Simulated Destinations, Routing & Full Audit Logging
- **Objective:** Build the 3 local simulated destinations (`Bank`, `AI`, `Analytics`) and connect the complete `INPUT → DETECT → CLASSIFY → DECIDE → PROTECT → ROUTE → AUDIT` pipeline with MongoDB persistence.
- **Files to Modify:** `backend/app/api/routes/protection.py`, `backend/app/api/routes/audit.py`, `backend/app/api/routes/dashboard.py`, `backend/app/api/routes/outputs.py` (fix broken PDF or replace with clean JSON/CSV/valid report), `backend/app/integrations/ai/gateway.py`, `backend/app/main.py`, `backend/app/tests/test_api.py`.
- **Files to Create:** `backend/app/destinations/__init__.py`, `backend/app/destinations/bank.py`, `backend/app/destinations/ai.py`, `backend/app/destinations/analytics.py`, `backend/app/destinations/router.py`, `backend/app/api/routes/destinations.py`.
- **Expected Output:** Sending a request with a chosen destination (or compare-all-3 mode) protects the data, routes permitted payloads to the simulated receiver(s), blocks PL4 payloads from forwarding, stores destination receipts in `destination_deliveries`, and writes complete audit records (including `ALLOW`, `destination`, `privacy_level`, `routing_status`, and improved SHA-256 hash) to MongoDB.
- **Testing Requirements:** API integration tests against MongoDB verifying routing behavior for all 3 destinations, blocked PL4 forwarding, audit log creation for all actions, dashboard counts, and tenant isolation.

### Phase 5: Frontend Integration & UI Adaptation
- **Objective:** Adapt the existing React dashboard to MemShield-UPI without unnecessary redesign, remove fake auto-login/mock fallbacks, and display the complete 8-stage workflow.
- **Files to Modify:** `apps/web/index.html`, `apps/web/src/types/index.ts`, `apps/web/src/services/api.ts`, `apps/web/src/data/mockData.ts`, `apps/web/src/App.tsx`, `apps/web/src/components/Sidebar.tsx`, `Header.tsx`, `DataFlowBanner.tsx`, `AuthModal.tsx`, `tabs/OverviewTab.tsx`, `tabs/ProtectionPlaygroundTab.tsx`, `tabs/PoliciesTab.tsx`, `tabs/SessionsTab.tsx`, `tabs/AuditLogsTab.tsx`, `tabs/SettingsTab.tsx`, `tabs/IntegrationsTab.tsx`.
- **Files to Create / Rename:** Rename/repurpose `apps/web/src/components/tabs/MemoryShieldTab.tsx` → `apps/web/src/components/tabs/DestinationsTab.tsx` (Bank / AI / Analytics receipts viewer).
- **Expected Output:** Real login/register UI, destination selector & side-by-side comparison in playground, full `INPUT → DETECT → CLASSIFY → DECIDE → PROTECT → ROUTE → AUDIT → DISPLAY` visual trace, editable destination-aware policy matrix, live Bank/AI/Analytics receipt viewer, live MongoDB audit trail with PL/destination filters, honest error handling when backend is offline, and visible academic demo disclaimer.
- **Testing Requirements:** Run `npm run build` and `npm run lint` in `apps/web/`; manually test every tab end-to-end with the FastAPI backend and MongoDB running (login, wrong password rejection, single-destination send, compare-all-3, PL4 block, policy edit persistence, audit CSV export).

### Phase 6: Security Hardening, Documentation & Demo Polish
- **Objective:** Close remaining security gaps, update docs for viva/submission, and optionally provide clean local Docker setup.
- **Files to Modify:** `backend/app/core/config.py`, `backend/app/main.py` (CORS), `backend/app/schemas/db_schemas.py` (password validation), `README.md`, `docker-compose.yml` (optional: add MongoDB service & remove SQLite).
- **Files to Create:** Optional `backend/Dockerfile` and `apps/web/Dockerfile` (only if Docker run is desired for the project demo), `MEMSHIELD_UPI_TEST_CASES.md` (demo script & test evidence).
- **Expected Output:** Clean, reproducible project ready for B.Tech mini project evaluation with clear setup instructions for local MongoDB or MongoDB Atlas, accurate README architecture diagrams, and documented security posture.
- **Testing Requirements:** Run full `pytest` suite, run frontend `tsc`/build, verify `.env` is gitignored with no committed secrets, confirm CORS and JWT secret validation behavior, and execute complete live demo checklist.

---

## Current Project Status Summary

- **Inspection Complete:** All source files, configs, routes, engines, tests, and frontend components have been read and analyzed statically.
- **Existing Codebase Health:** Structurally clean and modular — great starting point for a B.Tech mini project — **but** currently targets generic AI/LLM protection with a **hybrid SQLite + MongoDB** setup, missing **PL1–PL4**, **OTP/PIN/Amount/Account detection**, **destination-aware policies**, **Tokenize/Anonymize/Pseudonymize**, and **Bank/AI/Analytics simulators**, plus several **mock fallback and auth/CORS/isolation issues**.
- **Runtime Verification:** None performed (per strict no-modification/no-install/no-rebuild inspection rules).
- **Ready for Next Step:** Waiting for your approval to begin **Phase 1 (MongoDB-Only Foundation & Cleanup)**. No code changes have been made.
