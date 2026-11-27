from datetime import datetime, date
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict

class PurchaseBase(BaseModel):
    metal: str
    purity: str
    weight_grams: Decimal
    rate_per_gram: Decimal
    making_charges: Decimal = Decimal("0.0")
    gst_percent: Decimal = Decimal("3.00")
    total_amount: Decimal
    bill_number: Optional[str] = None
    purchase_date: date
    notes: Optional[str] = None
    device_id: Optional[str] = None

class PurchaseCreate(PurchaseBase):
    pass

class PurchaseResponse(PurchaseBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
