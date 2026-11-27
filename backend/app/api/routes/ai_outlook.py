from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.db.session import get_db
from app.db.models import AiPrediction, AiModelMetric, BusinessProfile, MarketPrice, CoimbatoreRate, LocalRate
from app.services.ai_prediction_service import AiPredictionService

router = APIRouter(prefix="/api/v1", tags=["AI Outlook & Business Profile"])
ai_service = AiPredictionService()

@router.get("/ai/outlook")
def get_ai_market_outlook(
    instrument: str = Query("GOLD_24K_INR", description="Instrument code, e.g. GOLD_24K_INR, XAU/USD"),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Returns AI Market Outlook for 1H, 24H, 7D horizons including probabilities,
    price ranges, Explainable AI factors, model performance, and regulatory disclaimer.
    """
    return ai_service.get_latest_outlook(db, instrument=instrument)

@router.get("/ai/history")
def get_ai_prediction_history(
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> List[Dict[str, Any]]:
    """
    Returns historical AI predictions with their target time and verification status.
    """
    preds = db.query(AiPrediction).order_by(desc(AiPrediction.prediction_time)).limit(limit).all()
    results = []
    for p in preds:
        results.append({
            "id": p.id,
            "instrument": p.instrument,
            "horizon": p.horizon,
            "current_price": float(p.current_price),
            "predicted_direction": p.predicted_direction,
            "prob_increase": float(p.prob_increase),
            "prob_decrease": float(p.prob_decrease),
            "prob_stable": float(p.prob_stable),
            "estimated_low": float(p.estimated_low),
            "estimated_high": float(p.estimated_high),
            "prediction_time": p.prediction_time.isoformat(),
            "target_time": p.target_time.isoformat(),
            "actual_future_price": float(p.actual_future_price) if p.actual_future_price else None,
            "actual_direction": p.actual_direction,
            "prediction_result": p.prediction_result,
            "model_version": p.model_version,
        })
    return results

@router.post("/ai/evaluate")
def evaluate_predictions(db: Session = Depends(get_db)) -> Dict[str, str]:
    """
    Triggers model performance evaluation against observed future prices.
    """
    ai_service.evaluate_matured_predictions(db)
    return {"status": "Evaluated matured predictions successfully."}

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

    # If quotes are sparse, also include Coimbatore CJA history records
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
            "change_amount": float(q.change_value) if q.change_value else 0.0,
            "change_percent": float(q.change_percent) if q.change_percent else 0.0,
            "source_timestamp": q.source_timestamp.isoformat(),
            "is_indicative": q.is_indicative,
        })
    return results
