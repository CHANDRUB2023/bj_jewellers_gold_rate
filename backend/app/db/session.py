import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings
from app.core.logging import logger
from app.db.models import Base

# Track database runtime info
_db_info = {
    "engine": "unknown",
    "connected": False,
    "database": "unknown",
    "user": "unknown",
    "error": None,
}

def get_engine():
    global _db_info
    db_url = settings.DATABASE_URL

    # Normalize cloud provider DATABASE_URL (Render, Neon, Supabase) to psycopg v3 driver
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql+psycopg://", 1)
    elif db_url.startswith("postgresql://") and not db_url.startswith("postgresql+psycopg://"):
        db_url = db_url.replace("postgresql://", "postgresql+psycopg://", 1)

    if "postgresql" in db_url:
        try:
            eng = create_engine(
                db_url,
                pool_pre_ping=True,
                pool_size=10,
                max_overflow=20,
            )
            # Test connection explicitly
            with eng.connect() as conn:
                row = conn.execute(text("SELECT current_database(), current_user, version();")).fetchone()
                db_name, db_user, db_version = row[0], row[1], row[2]
                logger.info(f"[DATABASE] Connected to PostgreSQL: db='{db_name}', user='{db_user}', version='{db_version}'")
                _db_info.update({
                    "engine": "PostgreSQL",
                    "connected": True,
                    "database": db_name,
                    "user": db_user,
                    "version": db_version,
                    "error": None,
                })
            return eng
        except Exception as e:
            err_msg = (
                f"FATAL: Failed to connect to PostgreSQL at '{db_url.split('@')[-1]}': {e}. "
                "Silent SQLite fallback is DISABLED in production/dev mode. "
                "Verify that PostgreSQL Windows service is running and credentials in .env are valid."
            )
            logger.error(f"[DATABASE] {err_msg}")
            _db_info.update({
                "engine": "PostgreSQL (FAILED)",
                "connected": False,
                "error": str(e),
            })
            # Explicit fail - do not mask real database errors!
            raise RuntimeError(err_msg) from e
    elif "sqlite" in db_url:
        logger.info(f"[DATABASE] Explicit SQLite mode configured: '{db_url}'")
        eng = create_engine(db_url, connect_args={"check_same_thread": False})
        _db_info.update({
            "engine": "SQLite",
            "connected": True,
            "database": db_url.split("///")[-1],
            "user": "local",
            "error": None,
        })
        return eng
    else:
        raise ValueError(f"Unsupported database scheme in DATABASE_URL: {db_url}")

engine = get_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db_info() -> dict:
    return _db_info

from sqlalchemy import text

def init_db():
    Base.metadata.create_all(bind=engine)
    try:
        with engine.connect() as conn:
            conn.execute(text("ALTER TABLE local_rates ADD COLUMN IF NOT EXISTS high NUMERIC(12, 2);"))
            conn.execute(text("ALTER TABLE local_rates ADD COLUMN IF NOT EXISTS low NUMERIC(12, 2);"))
            conn.execute(text("ALTER TABLE local_rates ADD COLUMN IF NOT EXISTS source_type VARCHAR(20) DEFAULT 'AUTOMATIC';"))
            conn.execute(text("ALTER TABLE local_rates ADD COLUMN IF NOT EXISTS operator VARCHAR(50) DEFAULT 'system';"))
            conn.commit()
    except Exception as e:
        logger.warning(f"[DATABASE] Schema check notice: {e}")
    logger.info("[DATABASE] Verified and initialized database schema tables in PostgreSQL.")

def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
