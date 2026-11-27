from datetime import datetime, timezone
from decimal import Decimal
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.db.session import get_db
from app.db.models import LocalRate
from app.core.security import verify_write_access
from app.schemas.market import LocalRateResponse

router = APIRouter(prefix="/api/v1/local-rates", tags=["Local Rates"])

class LocalRateCreateRequest(BaseModel):
    city: str
    dealer_name: str
    metal: str = "GOLD"
    purity: str = "22K"
    buy_rate: Decimal
    sell_rate: Decimal
    unit: str = "10g"

@router.get("", response_model=List[LocalRateResponse])
def get_local_dealer_rates(
    city: Optional[str] = Query(None, description="Optional city filter (e.g. Chennai, Coimbatore)"),
    db: Session = Depends(get_db),
):
    query = db.query(LocalRate).order_by(desc(LocalRate.quoted_at))
    if city:
        query = query.filter(LocalRate.city.ilike(f"%{city}%"))
    rates = query.limit(50).all()
    return [LocalRateResponse.model_validate(r) for r in rates]

@router.post("", response_model=LocalRateResponse, status_code=status.HTTP_201_CREATED)
def record_local_dealer_quote(
    payload: LocalRateCreateRequest,
    auth: dict = Depends(verify_write_access),
    db: Session = Depends(get_db),
):
    new_rate = LocalRate(
        city=payload.city.strip(),
        dealer_name=payload.dealer_name.strip(),
        metal=payload.metal.upper().strip(),
        purity=payload.purity.strip(),
        buy_rate=payload.buy_rate,
        sell_rate=payload.sell_rate,
        unit=payload.unit,
        quoted_at=datetime.now(timezone.utc),
        verified=True,
    )
    db.add(new_rate)
    db.commit()
    db.refresh(new_rate)
    return LocalRateResponse.model_validate(new_rate)
