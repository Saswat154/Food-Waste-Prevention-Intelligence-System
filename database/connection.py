"""
Database connection manager for Supabase PostgreSQL.
Provides safe engine creation, schema initialization, and connection health checks.
"""

import logging
from pathlib import Path
from typing import Optional, Tuple
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from config import Config

logger = logging.getLogger(__name__)

_engine: Optional[Engine] = None


def get_engine() -> Optional[Engine]:
    """Return a cached SQLAlchemy engine if SUPABASE_DB_URL is configured."""
    global _engine
    if _engine is not None:
        return _engine

    if not Config.has_database_url():
        return None

    try:
        _engine = create_engine(
            Config.SUPABASE_DB_URL,
            pool_pre_ping=True,
            pool_size=5,
            max_overflow=10,
            connect_args={"connect_timeout": 10},
        )
        return _engine
    except Exception as exc:
        logger.error("Failed to create database engine: %s", exc)
        return None


def check_connection() -> Tuple[bool, str]:
    """Test database connectivity and return (is_connected, status_message)."""
    engine = get_engine()
    if engine is None:
        return False, "SUPABASE_DB_URL not configured. Running in Demo Mode."

    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True, "Connected to Supabase PostgreSQL."
    except Exception as exc:
        return False, f"Database connection failed: {exc}"


def init_schema() -> Tuple[bool, str]:
    """Initialize database tables from schema.sql if connected."""
    engine = get_engine()
    if engine is None:
        return False, "No database configured."

    schema_path = Path(__file__).resolve().parent / "schema.sql"
    if not schema_path.exists():
        return False, "schema.sql not found."

    try:
        sql_content = schema_path.read_text(encoding="utf-8")
        with engine.begin() as conn:
            for statement in sql_content.split(";"):
                stmt = statement.strip()
                if stmt:
                    conn.execute(text(stmt))
        return True, "Database schema initialized successfully."
    except Exception as exc:
        logger.error("Schema initialization failed: %s", exc)
        return False, f"Schema initialization failed: {exc}"
