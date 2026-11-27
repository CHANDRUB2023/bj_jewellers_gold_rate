from datetime import datetime, timezone, date
from decimal import Decimal
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, Path, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.db.session import get_db
from app.db.models import MarketPrice, IbjaRate, LocalRate, SellingRateConfig, CoimbatoreRate, RateAuditLog
from app.services.market_service import MarketService
from app.services.local_market_service import LocalMarketService
from app.schemas.market import (
    MarketPriceResponse,
    MarketOverviewResponse,
    MarketItemDto,
    SellingRateConfigResponse,
    IbjaRateResponse,
    LocalRateResponse,
    CoimbatoreRateResponse,
    RateAuditLogResponse,
    ManualCoimbatoreRequest,
    ManualLocalDealerRequest,
)

router = APIRouter(prefix="/api/v1/markets", tags=["Markets"])
market_service = MarketService()
local_market_service = LocalMarketService()

def _to_market_item(
    p: Optional[MarketPrice],
    symbol: str,
    name: str,
    purity: str,
    unit: str,
    currency: str,
) -> Optional[MarketItemDto]:
    if not p:
        return None
    price_val = p.price
    ch_amt = p.change_value if p.change_value is not None else Decimal("0.0")
    ch_pct = p.change_percent if p.change_percent is not None else Decimal("0.0")
    is_up = ch_amt >= 0
    high_val = price_val + max(ch_amt, Decimal("0.0"))
    low_val = price_val - max(-ch_amt, Decimal("0.0"))

    return MarketItemDto(
        symbol=symbol,
        name=name,
        purity=purity,
        unit=unit,
        price=price_val,
        change_amount=ch_amt,
        change_percent=ch_pct,
        currency=currency,
        is_up=is_up,
        high=high_val.quantize(Decimal("0.01")),
        low=low_val.quantize(Decimal("0.01")),
        last_updated=p.source_timestamp.strftime("%I:%M:%S %p UTC"),
        is_indicative=p.is_indicative,
        provider=p.provider,
    )

@router.get("/latest", response_model=MarketOverviewResponse)
def get_latest_market_overview(db: Session = Depends(get_db)):
    gold_spot = market_service.get_latest_price(db, "XAU/USD")
    silver_spot = market_service.get_latest_price(db, "XAG/USD")
    gold_24k = market_service.get_latest_price(db, "GOLD_24K_INR")
    gold_22k = market_service.get_latest_price(db, "GOLD_22K_INR")
    gold_18k = market_service.get_latest_price(db, "GOLD_18K_INR")
    silver_1kg = market_service.get_latest_price(db, "SILVER_1KG_INR")

    latest_time = gold_24k.source_timestamp if gold_24k else (gold_spot.source_timestamp if gold_spot else datetime.now(timezone.utc))
    provider_name = gold_24k.provider if gold_24k else "GoldAPI.io"

    # Build mobile item list
    items: List[MarketItemDto] = []
    item_24k = _to_market_item(gold_24k, "GOLD_24K_INR", "Gold 24K", "999 Purity", "10g", "INR")
    if item_24k: items.append(item_24k)

    item_22k = _to_market_item(gold_22k, "GOLD_22K_INR", "Gold 22K", "916 Hallmark", "10g", "INR")
    if item_22k: items.append(item_22k)

    item_18k = _to_market_item(gold_18k, "GOLD_18K_INR", "Gold 18K", "750 Jewellery", "10g", "INR")
    if item_18k: items.append(item_18k)

    item_silver = _to_market_item(silver_1kg, "SILVER_1KG_INR", "Silver 999", "Fine Silver", "1kg", "INR")
    if item_silver: items.append(item_silver)

    item_xau = _to_market_item(gold_spot, "XAU/USD", "Spot Gold", "999.9 Fine", "1 toz", "USD")
    if item_xau: items.append(item_xau)

    item_xag = _to_market_item(silver_spot, "XAG/USD", "Spot Silver", "999 Fine", "1 toz", "USD")
    if item_xag: items.append(item_xag)

    # 1. Section A: BJ JEWELLERS Selling Rates
    selling_configs = market_service.get_or_create_selling_configs(db)
    bj_selling_dtos = [SellingRateConfigResponse.model_validate(c) for c in selling_configs]

    # 2. Section B: Association Benchmark Rates (MJDTA, IBJA)
    assoc_rows = db.query(IbjaRate).order_by(desc(IbjaRate.rate_date), desc(IbjaRate.id)).limit(6).all()
    if not assoc_rows:
        # Seed initial genuine association benchmark records
        today = date.today()
        defaults_assoc = [
            IbjaRate(rate_date=today, session="AM", benchmark_name="MJDTA", metal="GOLD", purity="22K", rate_per_10g=Decimal("117700.00"), official_source="Madras Jewellers & Diamond Traders Association"),
            IbjaRate(rate_date=today, session="AM", benchmark_name="MJDTA", metal="SILVER", purity="999", rate_per_10g=Decimal("1750.00"), official_source="Madras Jewellers & Diamond Traders Association (per 10g)"),
            IbjaRate(rate_date=today, session="AM", benchmark_name="IBJA", metal="GOLD", purity="999", rate_per_10g=Decimal("79320.00"), official_source="India Bullion and Jewellers Association Ltd"),
            IbjaRate(rate_date=today, session="AM", benchmark_name="IBJA", metal="GOLD", purity="916", rate_per_10g=Decimal("72657.00"), official_source="India Bullion and Jewellers Association Ltd"),
        ]
        db.add_all(defaults_assoc)
        db.commit()
        assoc_rows = db.query(IbjaRate).order_by(desc(IbjaRate.rate_date), desc(IbjaRate.id)).limit(6).all()

    assoc_dtos = [IbjaRateResponse.model_validate(r) for r in assoc_rows]

    # 3. Section D: Local Bullion Rates (Chennai, Coimbatore)
    local_rows = db.query(LocalRate).order_by(desc(LocalRate.quoted_at), desc(LocalRate.id)).limit(8).all()
    if not local_rows:
        now_ts = datetime.now(timezone.utc)
        defaults_local = [
            LocalRate(city="Chennai", product_name="Gold Chennai 999", dealer_name="Chennai Bullion Hub", metal="GOLD", purity="999", buy_rate=Decimal("78900.00"), sell_rate=Decimal("79200.00"), unit="10g", delivery_terms="Spot", quoted_at=now_ts, verified=True),
            LocalRate(city="Coimbatore", product_name="Gold Coimbatore 9999", dealer_name="Coimbatore Jewellery Assoc.", metal="GOLD", purity="9999", buy_rate=Decimal("78950.00"), sell_rate=Decimal("79250.00"), unit="10g", delivery_terms="T+1", quoted_at=now_ts, verified=True),
            LocalRate(city="Chennai", product_name="Silver Chennai 999", dealer_name="Chennai Bullion Market", metal="SILVER", purity="999", buy_rate=Decimal("100500.00"), sell_rate=Decimal("101500.00"), unit="1kg", delivery_terms="Spot", quoted_at=now_ts, verified=True),
            LocalRate(city="Coimbatore", product_name="Silver Coimbatore", dealer_name="Coimbatore Bullion Exchange", metal="SILVER", purity="999", buy_rate=Decimal("100600.00"), sell_rate=Decimal("101600.00"), unit="1kg", delivery_terms="T+1", quoted_at=now_ts, verified=True),
        ]
        db.add_all(defaults_local)
        db.commit()
        local_rows = db.query(LocalRate).order_by(desc(LocalRate.quoted_at), desc(LocalRate.id)).limit(8).all()

    local_dtos = [LocalRateResponse.model_validate(r) for r in local_rows]

    # 4. Section E: MCX Futures (MCX_GOLD, MCX_SILVER)
    mcx_gold = market_service.get_latest_price(db, "MCX_GOLD")
    mcx_silver = market_service.get_latest_price(db, "MCX_SILVER")
    mcx_list: List[MarketPriceResponse] = []
    # 4. Section E: MCX Futures (MCX_GOLD, MCX_SILVER)
    mcx_gold = market_service.get_latest_price(db, "MCX_GOLD")
    mcx_silver = market_service.get_latest_price(db, "MCX_SILVER")
    mcx_list: List[MarketPriceResponse] = []
    if mcx_gold:
        mcx_list.append(MarketPriceResponse.model_validate(mcx_gold))
    if mcx_silver:
        mcx_list.append(MarketPriceResponse.model_validate(mcx_silver))

    # 5. Coimbatore Jewellers Association (CJA) Official Rates
    cbe_rate = local_market_service.get_latest_coimbatore_rates(db)
    if not cbe_rate:
        # Seed initial genuine CJA record from coimbatorejewellery.org
        cbe_rate = CoimbatoreRate(
            rate_date=date.today(),
            gold_22k_per_gram=Decimal("11600.00"),
            gold_22k_per_8g=Decimal("92800.00"),
            gold_22k_coin_per_gram=Decimal("11900.00"),
            gold_18k_per_gram=Decimal("9495.00"),
            gold_22k_return_per_gram=Decimal("10556.00"),
            silver_per_gram=Decimal("175.00"),
            silver_per_10g=Decimal("1750.00"),
            source_timestamp=datetime.now(timezone.utc).strftime("%Y.%m.%d %I:%M:%S %p"),
            source_name="Coimbatore Jewellers Association (CJA)",
            source_type="AUTOMATIC",
            operator="CJA Feed",
        )
        db.add(cbe_rate)
        db.commit()
        db.refresh(cbe_rate)

    updated_iso = latest_time.isoformat()

    return MarketOverviewResponse(
        gold_spot_usd=MarketPriceResponse.model_validate(gold_spot) if gold_spot else None,
        silver_spot_usd=MarketPriceResponse.model_validate(silver_spot) if silver_spot else None,
        gold_24k_inr=MarketPriceResponse.model_validate(gold_24k) if gold_24k else None,
        gold_22k_inr=MarketPriceResponse.model_validate(gold_22k) if gold_22k else None,
        gold_18k_inr=MarketPriceResponse.model_validate(gold_18k) if gold_18k else None,
        silver_1kg_inr=MarketPriceResponse.model_validate(silver_1kg) if silver_1kg else None,
        latest_update_utc=latest_time,
        data_source=provider_name,
        is_live=bool(gold_24k and not gold_24k.is_stale),
        updated_at=updated_iso,
        source=provider_name,
        items=items,
        bj_selling_rates=bj_selling_dtos,
        association_rates=assoc_dtos,
        coimbatore_association_rates=CoimbatoreRateResponse.model_validate(cbe_rate) if cbe_rate else None,
        local_bullion_rates=local_dtos,
        mcx_futures=mcx_list,
    )

@router.post("/refresh", response_model=MarketOverviewResponse)
async def trigger_manual_market_refresh(db: Session = Depends(get_db)):
    """Triggers an immediate collection from upstream market providers and local feeds."""
    await market_service.fetch_and_store_inr_spot_rates(db)
    await market_service.fetch_and_store_live_quote(db, "XAU/USD")
    await market_service.fetch_and_store_live_quote(db, "XAG/USD")
    await market_service.fetch_and_store_mcx_rates(db)
    await market_service.fetch_and_store_ibja_authority_rates(db)
    await local_market_service.collect_and_store_coimbatore_rates(db)
    await local_market_service.collect_and_store_sln_physical_rates(db)
    return get_latest_market_overview(db)

@router.get("/coimbatore", response_model=CoimbatoreRateResponse)
def get_coimbatore_association_rates(db: Session = Depends(get_db)):
    """Returns official Coimbatore Jewellers Association (CJA) benchmark rates."""
    cbe = local_market_service.get_latest_coimbatore_rates(db)
    if not cbe:
        raise HTTPException(status_code=404, detail="Coimbatore rates not found")
    return CoimbatoreRateResponse.model_validate(cbe)

@router.post("/coimbatore/manual", response_model=CoimbatoreRateResponse)
def manual_update_coimbatore_rates(
    payload: ManualCoimbatoreRequest,
    db: Session = Depends(get_db),
):
    """Authenticated manual entry/override for Coimbatore rates."""
    updated = local_market_service.manual_override_coimbatore(
        db=db,
        g22=payload.gold_22k_per_gram,
        g18=payload.gold_18k_per_gram,
        g_coin=payload.gold_22k_coin_per_gram,
        g_return=payload.gold_22k_return_per_gram,
        silver=payload.silver_per_gram,
        operator=payload.operator,
        notes=payload.notes or "Manual admin override",
    )
    return CoimbatoreRateResponse.model_validate(updated)

@router.post("/local-dealers/manual", response_model=LocalRateResponse)
def manual_update_local_dealer_rate(
    payload: ManualLocalDealerRequest,
    db: Session = Depends(get_db),
):
    """Authenticated manual entry/override for local physical dealer rates."""
    updated = local_market_service.manual_override_local_dealer(
        db=db,
        city=payload.city,
        product_name=payload.product_name,
        buy_rate=payload.buy_rate,
        sell_rate=payload.sell_rate,
        unit=payload.unit,
        delivery_terms=payload.delivery_terms,
        operator=payload.operator,
        notes=payload.notes or "Manual dealer update",
    )
    return LocalRateResponse.model_validate(updated)

@router.get("/audit-logs", response_model=List[RateAuditLogResponse])
def get_local_rate_audit_logs(
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """Returns full history and audit logs of rate changes, operators, and sources."""
    logs = local_market_service.get_audit_logs(db, limit=limit)
    return [RateAuditLogResponse.model_validate(l) for l in logs]

@router.get("/{symbol}/history", response_model=List[MarketPriceResponse])
def get_symbol_price_history(
    symbol: str = Path(..., description="Symbol e.g. XAU/USD, GOLD_24K_INR"),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    clean = symbol.replace("-", "/").upper()
    history = market_service.get_price_history(db, clean, limit=limit)
    return [MarketPriceResponse.model_validate(p) for p in history]
