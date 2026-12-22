from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import (
    ai,
    audit,
    auth,
    dashboard,
    destinations,
    detection,
    outputs,
    policies,
    protection,
    sessions,
    speech,
)
from app.core.config import settings
from app.db.mongodb import close_mongo_connection, connect_to_mongo, ping_mongo
from app.repositories.provider import get_persistence_mode


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Connect to MongoDB (sole database)
    await connect_to_mongo()
    yield
    # Shutdown: Close MongoDB connection
    await close_mongo_connection()


app = FastAPI(
    title="MemShield-UPI API",
    description="Destination-aware privacy protection middleware powered by MongoDB.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Configure CORS for React frontend (supports localhost, custom FRONTEND_URL, and Vercel domains)
allowed_origins = list(settings.CORS_ORIGINS)
if settings.FRONTEND_URL:
    for url in settings.FRONTEND_URL.split(","):
        trimmed = url.strip().rstrip("/")
        if trimmed and trimmed not in allowed_origins:
            allowed_origins.append(trimmed)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins if settings.APP_ENV == "production" and "*" not in allowed_origins else ["*"],
    allow_origin_regex=r"https://.*\.vercel\.app" if settings.APP_ENV == "production" else None,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def core_health_check():
    """Core middleware health endpoint (does not fail when Dev 1 MongoDB is not running)."""
    mongo_ok = await ping_mongo()
    return {
        "status": "healthy",
        "service": "MemShield-UPI",
        "title": "Destination-Aware Privacy Protection Middleware",
        "engine_status": "active",
        "persistence_mode": get_persistence_mode(),
        "mongodb_status": "connected" if mongo_ok else "not_connected",
    }


@app.get("/api/v1/health")
async def health_check():
    is_healthy = await ping_mongo()
    payload = {
        "status": "healthy" if is_healthy else "unhealthy",
        "database": "healthy" if is_healthy else "unhealthy",
        "database_type": "mongodb",
        "database_name": settings.MONGODB_DB_NAME,
        "mongodb_vault": "connected" if is_healthy else "disconnected",
        "protection_engine": "active",
        "ai_gateway": "active",
    }
    return JSONResponse(status_code=200 if is_healthy else 503, content=payload)


# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(protection.router, prefix="/api/v1/protection", tags=["Protection"])
app.include_router(policies.router, prefix="/api/v1/policies", tags=["Policies"])
app.include_router(sessions.router, prefix="/api/v1/sessions", tags=["Sessions"])
app.include_router(detection.router, prefix="/api/v1/detection", tags=["Detection"])
app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["Dashboard"])
app.include_router(audit.router, prefix="/api/v1/audit", tags=["Audit"])
app.include_router(destinations.router, prefix="/api/v1/destinations", tags=["Destinations"])
app.include_router(ai.router, prefix="/api/v1/ai", tags=["AI"])
app.include_router(speech.router, prefix="/api/v1/speech", tags=["Speech"])
app.include_router(outputs.router, prefix="/api/v1/outputs", tags=["Outputs"])
