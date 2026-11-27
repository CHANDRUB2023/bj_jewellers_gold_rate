from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict

class PriceAlertBase(BaseModel):
    instrument: str
    target_price: Decimal
    condition: str  # ABOVE or BELOW
    device_id: Optional[str] = None
    is_active: bool = True

class PriceAlertCreate(PriceAlertBase):
    pass

class PriceAlertUpdate(BaseModel):
    is_active: Optional[bool] = None
    target_price: Optional[Decimal] = None
    condition: Optional[str] = None

class PriceAlertResponse(PriceAlertBase):
    id: int
    triggered_at: Optional[datetime] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
