"""
FastAPI application entry point for the Agentic AI B2B Prospecting Platform.
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.config import settings
from app.memory.sqlite_store import init_database

# ── Create FastAPI app ─────────────────────────────────────────────────────────

app = FastAPI(
    title="Agentic AI B2B Prospecting Platform",
    description="An AI-powered platform for B2B lead discovery, enrichment, validation, and outreach",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS Middleware ────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
    print(f"[KEY] OpenAI: {'YES' if settings.has_openai else 'NO (using mock)'}")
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
