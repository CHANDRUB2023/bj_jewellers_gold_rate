from datetime import datetime, timezone, timedelta
from decimal import Decimal
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_
from app.core.logging import logger
from app.db.models import GoldCandle, MarketPrice

INTERVAL_MINUTES = {
    "1m": 1,
    "5m": 5,
    "15m": 15,
    "1h": 60,
    "4h": 240,
    "1d": 1440,
    "1w": 10080,
}

class CandleService:
    def get_candles(
        self,
        db: Session,
        instrument: str = "XAU/USD",
        interval: str = "1h",
        limit: int = 100,
    ) -> List[GoldCandle]:
        candles = (
            db.query(GoldCandle)
            .filter(
                and_(
                    GoldCandle.instrument == instrument,
                    GoldCandle.interval == interval,
                )
            )
            .order_by(desc(GoldCandle.candle_start))
            .limit(limit)
            .all()
        )
        return list(reversed(candles))

    def record_tick_and_update_candles(self, db: Session, quote: MarketPrice):
        """
        Aggregates the incoming quote into real sampled OHLC candles for supported intervals.
        Marks candles with is_sampled = True and tracks sample_count.
        """
        now = quote.source_timestamp.astimezone(timezone.utc)
        price = quote.price

        for interval, minutes in INTERVAL_MINUTES.items():
            try:
                # Calculate boundary
                # Floor datetime to interval boundary
                total_seconds = minutes * 60
                epoch = int(now.timestamp())
                boundary_epoch = epoch - (epoch % total_seconds)
                candle_start = datetime.fromtimestamp(boundary_epoch, tz=timezone.utc)
                candle_end = candle_start + timedelta(seconds=total_seconds)

                existing = (
                    db.query(GoldCandle)
                    .filter(
                        and_(
                            GoldCandle.instrument == quote.instrument,
                            GoldCandle.interval == interval,
                            GoldCandle.candle_start == candle_start,
                        )
                    )
                    .first()
                )

                if existing:
                    # Update candle
                    if price > existing.high_price:
                        existing.high_price = price
                    if price < existing.low_price:
                        existing.low_price = price
                    existing.close_price = price
                    existing.sample_count += 1
                else:
                    new_candle = GoldCandle(
                        instrument=quote.instrument,
                        interval=interval,
                        candle_start=candle_start,
                        candle_end=candle_end,
                        open_price=price,
                        high_price=price,
                        low_price=price,
                        close_price=price,
                        volume=Decimal("1.0"),
                        is_sampled=True,
                        sample_count=1,
                    )
                    db.add(new_candle)
                db.commit()
            except Exception as e:
                db.rollback()
                logger.error(f"Error aggregating candle for {interval}: {e}")
