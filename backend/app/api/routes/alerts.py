from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.db.session import get_db
from app.db.models import PriceAlert
from app.core.security import verify_write_access
from app.schemas.alert import PriceAlertCreate, PriceAlertUpdate, PriceAlertResponse

router = APIRouter(prefix="/api/v1/alerts", tags=["Price Alerts"])

@router.get("", response_model=List[PriceAlertResponse])
def get_alerts(
    device_id: Optional[str] = Query(None, description="Filter alerts by device ID"),
    db: Session = Depends(get_db),
):
    query = db.query(PriceAlert).order_by(desc(PriceAlert.created_at))
    if device_id:
        query = query.filter(PriceAlert.device_id == device_id)
    alerts = query.limit(100).all()
    return [PriceAlertResponse.model_validate(a) for a in alerts]

@router.post("", response_model=PriceAlertResponse, status_code=status.HTTP_201_CREATED)
def create_price_alert(
    payload: PriceAlertCreate,
    auth: dict = Depends(verify_write_access),
    db: Session = Depends(get_db),
):
    clean_cond = payload.condition.upper().strip()
    if clean_cond not in ("ABOVE", "BELOW"):
        raise HTTPException(status_code=400, detail="Condition must be 'ABOVE' or 'BELOW'")

    alert = PriceAlert(
        device_id=payload.device_id,
        instrument=payload.instrument.strip(),
        target_price=payload.target_price,
        condition=clean_cond,
        is_active=payload.is_active,
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return PriceAlertResponse.model_validate(alert)

@router.patch("/{alert_id}", response_model=PriceAlertResponse)
def update_price_alert(
    alert_id: int,
    payload: PriceAlertUpdate,
    auth: dict = Depends(verify_write_access),
    db: Session = Depends(get_db),
):
    alert = db.query(PriceAlert).filter(PriceAlert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    if payload.is_active is not None:
        alert.is_active = payload.is_active
    if payload.target_price is not None:
        alert.target_price = payload.target_price
    if payload.condition is not None:
        alert.condition = payload.condition.upper().strip()

    db.commit()
    db.refresh(alert)
    return PriceAlertResponse.model_validate(alert)
