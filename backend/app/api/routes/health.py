from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.db.session import get_db, get_db_info
from app.jobs.market_collector import last_successful_collection, scheduler

router = APIRouter(tags=["Health"])

@router.get("/health")
@router.get("/api/v1/health")
def health_check(db: Session = Depends(get_db)):
    db_healthy = False
    quote_count = 0
    candle_count = 0
    try:
        db.execute(text("SELECT 1;"))
        db_healthy = True
        q_row = db.execute(text("SELECT count(*) FROM market_prices;")).fetchone()
        quote_count = q_row[0] if q_row else 0
        c_row = db.execute(text("SELECT count(*) FROM gold_candles;")).fetchone()
        candle_count = c_row[0] if c_row else 0
    except Exception:
        db_healthy = False

    db_meta = get_db_info()

    return {
        "status": "healthy" if db_healthy else "degraded",
        "app": "BJ JEWELLERS Market Backend",
        "database": {
            "connected": db_healthy,
            "engine": db_meta.get("engine"),
            "database_name": db_meta.get("database"),
            "user": db_meta.get("user"),
            "stored_quotes_count": quote_count,
            "stored_candles_count": candle_count,
        },
        "scheduler": {
            "running": scheduler.running if hasattr(scheduler, "running") else False,
        },
        "market_collector": {
            "last_xau_fetch": last_successful_collection.get("XAU/USD"),
            "last_xag_fetch": last_successful_collection.get("XAG/USD"),
        },
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }
