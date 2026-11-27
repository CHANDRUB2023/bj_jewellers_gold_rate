from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.db.session import get_db
from app.db.models import BusinessProfile, MarketPrice, CoimbatoreRate, LocalRate
from app.services.ai_prediction_service import AiPredictionService

router = APIRouter(prefix="/api/v1", tags=["AI Outlook & Business Profile"])
ai_service = AiPredictionService()

@router.get("/ai/outlook")
def get_ai_market_outlook(
    instrument: str = Query("GOLD_24K_INR", description="Instrument code, e.g. GOLD_24K_INR, XAU/USD"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Returns Simple AI Market Outlook for Next 24H and Next 7D horizons
    including current verified rate, predicted direction, expected range,
    prediction timestamp, and mandatory regulatory disclaimer.
    """
    return ai_service.get_latest_outlook(db, instrument=instrument)

@router.get("/business/profile")
def get_business_profile(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Returns verified official enterprise profile and MSME Udyam registration metadata.
    """
    profile = db.query(BusinessProfile).first()
    if not profile:
        profile = BusinessProfile()
        db.add(profile)
        db.commit()
        db.refresh(profile)

    return {
        "brand_name": profile.brand_name,
        "registered_name": profile.registered_name,
        "business_type": profile.business_type,
        "established_year": profile.established_year,
        "enterprise_classification": profile.enterprise_classification,
        "major_activity": profile.major_activity,
        "date_of_incorporation": profile.date_of_incorporation.isoformat() if profile.date_of_incorporation else "2010-04-01",
        "date_of_commencement": profile.date_of_commencement.isoformat() if profile.date_of_commencement else "2010-04-01",
        "udyam_registration_date": profile.udyam_registration_date.isoformat() if profile.udyam_registration_date else "2021-01-19",
        "nic_code": profile.nic_code,
        "industry": profile.industry,
        "udyam_registration_number": profile.udyam_registration_number,
        "udyam_number_disclaimer": "Confirmed as per supplied MSME Udyam Registration Certificate.",
        "address": f"{profile.address_line1}, {profile.city}, {profile.state}, {profile.country}",
        "address_line1": profile.address_line1,
        "city": profile.city,
        "state": profile.state,
        "country": profile.country,
        "phone1": profile.phone1,
        "phone2": profile.phone2,
        "email": profile.email,
        "whatsapp": profile.whatsapp,
        "official_udyam_url": profile.official_udyam_url,
    }

@router.get("/rates/history")
def get_rates_history(
    instrument: Optional[str] = Query(None, description="Instrument filter e.g. GOLD_24K_INR, XAU/USD, COIMBATORE_22K"),
    category: Optional[str] = Query(None, description="Category filter e.g. COIMBATORE_CJA, PHYSICAL_BULLION, GLOBAL_SPOT"),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> List[Dict[str, Any]]:
    """
    Returns genuine historical market rate records stored in PostgreSQL.
    """
    query = db.query(MarketPrice)
    if instrument:
        query = query.filter(MarketPrice.instrument == instrument)
    if category:
        query = query.filter(MarketPrice.market_type == category)

    quotes = query.order_by(desc(MarketPrice.source_timestamp)).limit(limit).all()

    results = []
    for q in quotes:
        results.append({
            "id": q.id,
            "instrument": q.instrument,
            "market_type": q.market_type,
            "provider": q.provider,
            "price": float(q.price),
            "currency": q.currency,
            "unit": q.unit,
            "change_amount": float(getattr(q, "change_value", 0.0) or 0.0),
            "change_percent": float(getattr(q, "change_percent", 0.0) or 0.0),
            "source_timestamp": q.source_timestamp.isoformat() if q.source_timestamp else "",
            "is_indicative": getattr(q, "is_indicative", False) or False,
        })
    return results
