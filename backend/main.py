"""
FastAPI application entry point for the Agentic AI B2B Prospecting Platform.
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from app.api.routes import router
from app.config import settings
from app.memory.sqlite_store import init_database

# ── Rate Limiter ───────────────────────────────────────────────────────────────
# key_func: rate-limit per unique client IP address.
# default_limits: global ceiling (200 req/min) applied to every endpoint unless
#                 a tighter per-route @limiter.limit() decorator overrides it.

limiter = Limiter(key_func=get_remote_address, default_limits=["200/minute"])

# ── Create FastAPI app ─────────────────────────────────────────────────────────

app = FastAPI(
    title="Agentic AI B2B Prospecting Platform",
    description="An AI-powered platform for B2B lead discovery, enrichment, validation, and outreach",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Attach limiter to app state so route decorators can resolve it
app.state.limiter = limiter

# ── Middleware ─────────────────────────────────────────────────────────────────

# CORS — reads from ALLOWED_ORIGINS env var.
# Defaults to ["*"] for local development; restrict in production via .env.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# SlowAPI middleware intercepts requests and enforces rate limits
app.add_middleware(SlowAPIMiddleware)

# ── Exception Handlers ────────────────────────────────────────────────────────

# Returns HTTP 429 with a clear message when a rate limit is exceeded
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── Include routes ─────────────────────────────────────────────────────────────

app.include_router(router, prefix="/api")


# ── Startup Event ──────────────────────────────────────────────────────────────

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    print("[*] Initializing database...")
    init_database()
    print("[OK] Database initialized")
    print(f"[API] Docs available at http://{settings.HOST}:{settings.PORT}/docs")
    print(f"[CORS] Allowed origins: {settings.cors_origins}")
    print(f"[KEY] Groq: {'YES' if settings.has_groq else 'NO (using mock)'}")
    print(f"[KEY] SerpAPI: {'YES' if settings.has_serpapi else 'NO (using mock)'}")
    print(f"[KEY] Clearbit: {'YES' if settings.has_clearbit else 'NO (using mock)'}")
    print(f"[KEY] Hunter: {'YES' if settings.has_hunter else 'NO (using mock)'}")


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "running",
        "name": "Agentic AI B2B Prospecting Platform",
        "version": "1.0.0",
        "docs": "/docs",
    }


# ── Run ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
