from typing import List
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import SellingRateConfig
from app.services.market_service import MarketService
from app.core.security import verify_write_access
from app.schemas.market import SellingRateConfigResponse, SellingRateConfigUpdateRequest

router = APIRouter(prefix="/api/v1/selling-rates", tags=["Selling Rate Config"])
market_service = MarketService()

@router.get("", response_model=List[SellingRateConfigResponse])
def get_selling_rate_configs(db: Session = Depends(get_db)):
    """
    Returns admin-configured retail selling rules (spread, making charges, wastage, GST).
    Synchronizes with Android UI calculators and future billing systems.
    """
    configs = market_service.get_or_create_selling_configs(db)
    return [SellingRateConfigResponse.model_validate(c) for c in configs]

@router.patch("/{config_id}", response_model=SellingRateConfigResponse)
def update_selling_rate_config(
    config_id: int,
    payload: SellingRateConfigUpdateRequest,
    auth: dict = Depends(verify_write_access),
    db: Session = Depends(get_db),
):
    """
    Allows admin to update retail selling spread, making charges, or GST.
    Requires secure API key authentication.
    """
    config = db.query(SellingRateConfig).filter(SellingRateConfig.id == config_id).first()
    if not config:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Selling rate config not found")

    if payload.base_spread_inr is not None:
        config.base_spread_inr = payload.base_spread_inr
    if payload.making_charge_percent is not None:
        config.making_charge_percent = payload.making_charge_percent
    if payload.wastage_percent is not None:
        config.wastage_percent = payload.wastage_percent
    if payload.gst_percent is not None:
        config.gst_percent = payload.gst_percent
    if payload.is_active is not None:
        config.is_active = payload.is_active

    db.commit()
    db.refresh(config)
    return SellingRateConfigResponse.model_validate(config)
