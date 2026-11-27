from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.candle_service import CandleService
from app.schemas.candle import CandleListResponse, CandleItemDto

router = APIRouter(prefix="/api/v1/candles", tags=["Candles"])
candle_service = CandleService()

def canonical_instrument(sym: str) -> str:
    s = sym.strip().upper().replace("-", "/")
    if "24K" in s:
        return "GOLD_24K_INR"
    if "22K" in s:
        return "GOLD_22K_INR"
    if "SILVER" in s or "XAG" in s:
        return "XAG/USD"
    if "XAU" in s or "GOLD" in s:
        return "XAU/USD"
    return s

@router.get("", response_model=CandleListResponse)
def get_candles(
    instrument: Optional[str] = Query(None, description="Market symbol, e.g. XAU/USD, GOLD_24K_INR"),
    symbol: Optional[str] = Query(None, description="Alternative symbol parameter"),
    interval: str = Query("1h", pattern="^(1m|5m|15m|1h|4h|1d|1w)$", description="Candle interval"),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    target_sym = symbol or instrument or "GOLD_24K_INR"
    clean_inst = canonical_instrument(target_sym)

    candles = candle_service.get_candles(db, instrument=clean_inst, interval=interval, limit=limit)
    if not candles and clean_inst != "XAU/USD":
        # Fallback to XAU/USD candles if derivative candles not yet populated
        candles = candle_service.get_candles(db, instrument="XAU/USD", interval=interval, limit=limit)

    dto_list = [
        CandleItemDto(
            open_time=c.candle_start.isoformat(),
            close_time=c.candle_end.isoformat(),
            open_price=c.open_price,
            high_price=c.high_price,
            low_price=c.low_price,
            close_price=c.close_price,
            volume=c.volume,
            is_sampled=c.is_sampled,
        )
        for c in candles
    ]

    return CandleListResponse(
        symbol=target_sym,
        interval=interval,
        count=len(dto_list),
        candles=dto_list,
    )
