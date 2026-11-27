from datetime import datetime, date
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, ConfigDict

class MarketPriceBase(BaseModel):
    instrument: str
    provider: str
    market_type: str
    currency: str
    unit: str
    price: Decimal
    bid: Optional[Decimal] = None
    ask: Optional[Decimal] = None
    change_value: Optional[Decimal] = None
    change_percent: Optional[Decimal] = None
    is_indicative: bool = False
    is_stale: bool = False
    source_timestamp: datetime

class MarketPriceCreate(MarketPriceBase):
    pass

class MarketPriceResponse(MarketPriceBase):
    id: int
    received_timestamp: datetime

    model_config = ConfigDict(from_attributes=True)

class MarketItemDto(BaseModel):
    symbol: str
    name: str
    purity: str
    unit: str
    price: Decimal
    change_amount: Decimal
    change_percent: Decimal
    currency: str
    is_up: bool
    high: Decimal
    low: Decimal
    last_updated: str
    is_indicative: bool = False
    provider: str = ""

class IbjaRateResponse(BaseModel):
    id: int
    rate_date: date
    session: str
    benchmark_name: str = "IBJA"
    metal: str
    purity: str
    rate_per_10g: Decimal
    official_source: str
    verified_at: datetime

    model_config = ConfigDict(from_attributes=True)

class LocalRateResponse(BaseModel):
    id: int
    city: str
    product_name: str = "Gold 999"
    dealer_name: str
    metal: str
    purity: str
    buy_rate: Decimal
    sell_rate: Decimal
    high: Optional[Decimal] = None
    low: Optional[Decimal] = None
    unit: str
    delivery_terms: str = "T+1"
    quoted_at: datetime
    source_type: str = "AUTOMATIC"
    operator: str = "system"
    verified: bool

    model_config = ConfigDict(from_attributes=True)

class CoimbatoreRateResponse(BaseModel):
    id: int
    rate_date: date
    gold_22k_per_gram: Decimal
    gold_22k_per_8g: Decimal
    gold_22k_coin_per_gram: Decimal
    gold_18k_per_gram: Decimal
    gold_22k_return_per_gram: Decimal
    silver_per_gram: Decimal
    silver_per_10g: Decimal
    source_timestamp: Optional[str] = None
    source_name: str = "Coimbatore Jewellers Association (CJA)"
    source_type: str = "AUTOMATIC"
    operator: str = "system"
    is_active: bool = True

    model_config = ConfigDict(from_attributes=True)

class RateAuditLogResponse(BaseModel):
    id: int
    category: str
    product_name: str
    old_value: Optional[Decimal] = None
    new_value: Decimal
    source_type: str
    source_name: str
    operator: str
    notes: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ManualCoimbatoreRequest(BaseModel):
    gold_22k_per_gram: Decimal
    gold_18k_per_gram: Decimal
    gold_22k_coin_per_gram: Decimal
    gold_22k_return_per_gram: Decimal
    silver_per_gram: Decimal
    operator: str = "admin"
    notes: Optional[str] = "Manual admin update"

class ManualLocalDealerRequest(BaseModel):
    city: str
    product_name: str
    buy_rate: Decimal
    sell_rate: Decimal
    unit: str = "10g"
    delivery_terms: str = "T+1"
    operator: str = "admin"
    notes: Optional[str] = "Manual dealer quote"

class SellingRateConfigResponse(BaseModel):
    id: int
    metal: str
    purity: str
    base_spread_inr: Decimal
    making_charge_percent: Decimal
    wastage_percent: Decimal
    gst_percent: Decimal
    is_active: bool
    updated_by: str
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class SellingRateConfigUpdateRequest(BaseModel):
    base_spread_inr: Optional[Decimal] = None
    making_charge_percent: Optional[Decimal] = None
    wastage_percent: Optional[Decimal] = None
    gst_percent: Optional[Decimal] = None
    is_active: Optional[bool] = None

class MarketOverviewResponse(BaseModel):
    # Direct typed fields
    gold_spot_usd: Optional[MarketPriceResponse] = None
    silver_spot_usd: Optional[MarketPriceResponse] = None
    gold_24k_inr: Optional[MarketPriceResponse] = None
    gold_22k_inr: Optional[MarketPriceResponse] = None
    gold_18k_inr: Optional[MarketPriceResponse] = None
    silver_1kg_inr: Optional[MarketPriceResponse] = None

    # Overview metadata
    latest_update_utc: datetime
    data_source: str
    is_live: bool

    # Mobile-friendly aliases
    updated_at: str = ""
    source: str = ""

    # Mobile list payload for dynamic screens
    items: List[MarketItemDto] = []

    # Section A: BJ JEWELLERS Selling Rates
    bj_selling_rates: List[SellingRateConfigResponse] = []

    # Section B: Association Benchmark Rates (MJDTA, IBJA)
    association_rates: List[IbjaRateResponse] = []

    # Coimbatore Jewellers Association (CJA) Official Rates
    coimbatore_association_rates: Optional[CoimbatoreRateResponse] = None

    # Section D: Local Bullion Rates (Chennai, Coimbatore)
    local_bullion_rates: List[LocalRateResponse] = []

    # Section E: India Futures (MCX Genuine Authority Rates)
    mcx_futures: List[MarketPriceResponse] = []
