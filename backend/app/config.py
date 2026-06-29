"""
Application configuration loaded from environment variables.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env file
load_dotenv()


class Settings:
    """Application settings from environment variables."""

    # ── API Keys ──────────────────────────────────────────────────────────────
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    SERPAPI_KEY: str = os.getenv("SERPAPI_KEY", "")
    CLEARBIT_KEY: str = os.getenv("CLEARBIT_KEY", "")
    HUNTER_KEY: str = os.getenv("HUNTER_KEY", "")

    # ── LLM Settings ──────────────────────────────────────────────────────
    # Default: llama-3.3-70b-versatile (Groq). Override via LLM_MODEL env var.
    LLM_MODEL: str = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.7"))

    # ── Server Settings ───────────────────────────────────────────────────
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"

    # ── CORS ──────────────────────────────────────────────────────────────
    # Comma-separated list of allowed frontend origins.
    # Defaults to "*" (wide-open) for local development.
    # In production set: ALLOWED_ORIGINS=https://myapp.com,https://www.myapp.com
    ALLOWED_ORIGINS: str = os.getenv("ALLOWED_ORIGINS", "*")

    # ── Database ──────────────────────────────────────────────────────────
    DB_PATH: Path = Path(os.getenv("DB_PATH", str(Path(__file__).parent.parent.parent / "data" / "platform.db")))

    # ── Frontend ──────────────────────────────────────────────────────────
    BACKEND_URL: str = os.getenv("BACKEND_URL", "http://localhost:8000")

    # ── Mock Data ─────────────────────────────────────────────────────────
    USE_MOCK_DATA: bool = os.getenv("USE_MOCK_DATA", "true").lower() == "true"
    MOCK_DATA_DIR: Path = Path(os.getenv("MOCK_DATA_DIR", str(Path(__file__).parent.parent.parent / "data")))

    @property
    def cors_origins(self) -> list[str]:
        """Return parsed list of allowed CORS origins."""
        if self.ALLOWED_ORIGINS.strip() == "*":
            return ["*"]
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]

    @property
    def has_groq(self) -> bool:
        return bool(self.GROQ_API_KEY)

    @property
    def has_serpapi(self) -> bool:
        return bool(self.SERPAPI_KEY)

    @property
    def has_clearbit(self) -> bool:
        return bool(self.CLEARBIT_KEY)

    @property
    def has_hunter(self) -> bool:
        return bool(self.HUNTER_KEY)


settings = Settings()
