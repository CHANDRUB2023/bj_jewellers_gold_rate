from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.db.session import get_db
from app.db.models import Purchase
from app.core.security import verify_write_access
from app.schemas.purchase import PurchaseCreate, PurchaseResponse

router = APIRouter(prefix="/api/v1/purchases", tags=["Purchases"])

@router.get("", response_model=List[PurchaseResponse])
def get_purchases(
    device_id: Optional[str] = Query(None, description="Filter purchases by device ID"),
    db: Session = Depends(get_db),
):
    query = db.query(Purchase).order_by(desc(Purchase.purchase_date))
    if device_id:
        query = query.filter(Purchase.device_id == device_id)
    purchases = query.limit(200).all()
    return [PurchaseResponse.model_validate(p) for p in purchases]

@router.post("", response_model=PurchaseResponse, status_code=status.HTTP_201_CREATED)
def record_purchase(
    payload: PurchaseCreate,
    auth: dict = Depends(verify_write_access),
    db: Session = Depends(get_db),
):
    purchase = Purchase(
        device_id=payload.device_id,
        metal=payload.metal.upper().strip(),
        purity=payload.purity.strip(),
        weight_grams=payload.weight_grams,
        rate_per_gram=payload.rate_per_gram,
        making_charges=payload.making_charges,
        gst_percent=payload.gst_percent,
        total_amount=payload.total_amount,
        bill_number=payload.bill_number,
        purchase_date=payload.purchase_date,
        notes=payload.notes,
    )
    db.add(purchase)
    db.commit()
    db.refresh(purchase)
    return PurchaseResponse.model_validate(purchase)
