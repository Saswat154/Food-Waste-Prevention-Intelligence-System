"""
Central configuration module for WasteWise AI.
Loads environment variables safely with sensible defaults and zero hardcoded secrets.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file if present
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    """Application configuration."""

    APP_NAME: str = "WasteWise AI"
    APP_TAGLINE: str = "Think Smarter. Waste Less. Sustain More."
    APP_VERSION: str = "1.0.0"

    # Paths
    BASE_DIR: Path = BASE_DIR
    ASSETS_DIR: Path = BASE_DIR / "assets"
    IMAGES_DIR: Path = ASSETS_DIR / "images"
    STYLES_DIR: Path = ASSETS_DIR / "styles"

    # LLM / Gemini
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()

    # Database (Render PostgreSQL DATABASE_URL or SUPABASE_DB_URL)
    SUPABASE_DB_URL: str = (
        os.getenv("DATABASE_URL", "").strip()
        or os.getenv("SUPABASE_DB_URL", "").strip()
    )

    # RAG Settings
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2").strip()
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "500"))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "50"))

    # Environment
    APP_ENV: str = os.getenv("APP_ENV", "development").strip()
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").strip()

    @classmethod
    def has_gemini_key(cls) -> bool:
        return bool(cls.GEMINI_API_KEY and cls.GEMINI_API_KEY != "your_gemini_api_key_here")

    @classmethod
    def has_database_url(cls) -> bool:
        return bool(
            cls.SUPABASE_DB_URL
            and "projectref.supabase.co" not in cls.SUPABASE_DB_URL
            and cls.SUPABASE_DB_URL.startswith(("postgresql://", "postgres://"))
        )
