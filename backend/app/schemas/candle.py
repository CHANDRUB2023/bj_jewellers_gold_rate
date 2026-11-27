from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, ConfigDict

class CandleBase(BaseModel):
    instrument: str
    interval: str
    candle_start: datetime
    candle_end: datetime
    open_price: Decimal
    high_price: Decimal
    low_price: Decimal
    close_price: Decimal
    volume: Decimal = Decimal("0.0")
    is_sampled: bool = False
    sample_count: int = 1

class CandleResponse(CandleBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class CandleItemDto(BaseModel):
    open_time: str
    close_time: str
    open_price: Decimal
    high_price: Decimal
    low_price: Decimal
    close_price: Decimal
    volume: Decimal = Decimal("0.0")
    is_sampled: bool = False

class CandleListResponse(BaseModel):
    symbol: str
    interval: str
    count: int
    candles: List[CandleItemDto]
