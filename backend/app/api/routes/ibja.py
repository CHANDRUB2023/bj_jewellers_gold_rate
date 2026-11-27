from datetime import date
from typing import List, Optional
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.db.session import get_db
from app.db.models import IbjaRate
from app.core.security import verify_write_access
from app.schemas.market import IbjaRateResponse

router = APIRouter(prefix="/api/v1/ibja", tags=["IBJA"])

class IbjaCreateRequest(BaseModel):
    rate_date: date
    session: str  # AM or PM
    metal: str = "GOLD"
    purity: str  # e.g. 24K (999), 22K (916)
    rate_per_10g: Decimal
    official_source: str = "IBJA Published Daily Benchmark"

@router.get("/latest", response_model=List[IbjaRateResponse])
def get_latest_ibja_rates(db: Session = Depends(get_db)):
    rates = (
        db.query(IbjaRate)
        .order_by(desc(IbjaRate.rate_date), desc(IbjaRate.session))
        .limit(10)
        .all()
    )
    return [IbjaRateResponse.model_validate(r) for r in rates]

@router.post("", response_model=IbjaRateResponse, status_code=status.HTTP_201_CREATED)
def record_verified_ibja_rate(
    payload: IbjaCreateRequest,
    auth: dict = Depends(verify_write_access),
    db: Session = Depends(get_db),
):
    session_upper = payload.session.upper().strip()
    if session_upper not in ("AM", "PM"):
        raise HTTPException(status_code=400, detail="Session must be 'AM' or 'PM'")

    existing = (
        db.query(IbjaRate)
        .filter(
            IbjaRate.rate_date == payload.rate_date,
            IbjaRate.session == session_upper,
            IbjaRate.purity == payload.purity,
        )
        .first()
    )

    if existing:
        existing.rate_per_10g = payload.rate_per_10g
        existing.official_source = payload.official_source
        db.commit()
        db.refresh(existing)
        return IbjaRateResponse.model_validate(existing)

    new_rate = IbjaRate(
        rate_date=payload.rate_date,
        session=session_upper,
        metal=payload.metal.upper().strip(),
        purity=payload.purity.strip(),
        rate_per_10g=payload.rate_per_10g,
        official_source=payload.official_source,
    )
    db.add(new_rate)
    db.commit()
    db.refresh(new_rate)
    return IbjaRateResponse.model_validate(new_rate)
