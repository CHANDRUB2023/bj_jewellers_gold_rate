from datetime import datetime, timezone, date
from decimal import Decimal
from typing import Optional
from sqlalchemy import (
    Column, Integer, BigInteger, String, Text, Boolean,
    DateTime, Date, Numeric, UniqueConstraint, Index
)
from sqlalchemy.orm import declarative_base

Base = declarative_base()

def utc_now() -> datetime:
    return datetime.now(timezone.utc)

# BigInteger for PostgreSQL, Integer variant for SQLite autoincrement
IdBigInt = BigInteger().with_variant(Integer, "sqlite")

class DataSource(Base):
    __tablename__ = "data_sources"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(50), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    base_url = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

class Instrument(Base):
    __tablename__ = "instruments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(50), unique=True, nullable=False)
    metal = Column(String(20), nullable=False)
    purity = Column(String(20), nullable=False)
    unit = Column(String(20), nullable=False)
    currency = Column(String(10), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

class MarketPrice(Base):
    __tablename__ = "market_prices"

    id = Column(IdBigInt, primary_key=True, autoincrement=True)
    instrument = Column(String(50), nullable=False, index=True)
    provider = Column(String(50), nullable=False, index=True)
    market_type = Column(String(50), nullable=False)  # GLOBAL_SPOT, IBJA_BENCHMARK, LOCAL_DEALER
    currency = Column(String(10), nullable=False)
    unit = Column(String(20), nullable=False)
    price = Column(Numeric(14, 4), nullable=False)
    bid = Column(Numeric(14, 4), nullable=True)
    ask = Column(Numeric(14, 4), nullable=True)
    change_value = Column(Numeric(14, 4), nullable=True)
    change_percent = Column(Numeric(8, 4), nullable=True)
    is_indicative = Column(Boolean, default=False)
    is_stale = Column(Boolean, default=False)
    source_timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    received_timestamp = Column(DateTime(timezone=True), nullable=False, default=utc_now)

    __table_args__ = (
        Index("idx_market_prices_inst_time", "instrument", "source_timestamp"),
    )

class GoldCandle(Base):
    __tablename__ = "gold_candles"

    id = Column(IdBigInt, primary_key=True, autoincrement=True)
    instrument = Column(String(50), nullable=False)
    interval = Column(String(10), nullable=False)  # 1m, 5m, 15m, 1h, 1d, 1w
    candle_start = Column(DateTime(timezone=True), nullable=False)
    candle_end = Column(DateTime(timezone=True), nullable=False)
    open_price = Column(Numeric(14, 4), nullable=False)
    high_price = Column(Numeric(14, 4), nullable=False)
    low_price = Column(Numeric(14, 4), nullable=False)
    close_price = Column(Numeric(14, 4), nullable=False)
    volume = Column(Numeric(14, 2), default=Decimal("0.0"))
    is_sampled = Column(Boolean, default=False)
    sample_count = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utc_now)

    __table_args__ = (
        UniqueConstraint("instrument", "interval", "candle_start", name="uq_instrument_interval_time"),
        Index("idx_gold_candles_inst_interval", "instrument", "interval", "candle_start"),
    )

class IbjaRate(Base):
    __tablename__ = "ibja_rates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    rate_date = Column(Date, nullable=False)
    session = Column(String(10), nullable=False)  # AM or PM
    benchmark_name = Column(String(50), default="IBJA")  # IBJA or MJDTA
    metal = Column(String(20), nullable=False)
    purity = Column(String(20), nullable=False)
    rate_per_10g = Column(Numeric(12, 2), nullable=False)
    official_source = Column(String(255), default="IBJA Published Daily Benchmark")
    verified_at = Column(DateTime(timezone=True), default=utc_now)

    __table_args__ = (
        UniqueConstraint("rate_date", "session", "benchmark_name", "metal", "purity", name="uq_benchmark_date_session_purity_metal"),
    )

class LocalRate(Base):
    __tablename__ = "local_rates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    city = Column(String(50), nullable=False)  # Chennai, Coimbatore, Madurai, Salem
    product_name = Column(String(100), default="Gold 999")  # Gold Chennai 999, Gold Coimbatore 9999, Silver Chennai
    dealer_name = Column(String(100), nullable=False)
    metal = Column(String(20), nullable=False)
    purity = Column(String(20), nullable=False)
    buy_rate = Column(Numeric(12, 2), nullable=False)
    sell_rate = Column(Numeric(12, 2), nullable=False)
    high = Column(Numeric(12, 2), nullable=True)
    low = Column(Numeric(12, 2), nullable=True)
    unit = Column(String(20), default="10g")  # 10g, 1kg, 1g
    delivery_terms = Column(String(50), default="T+1")  # Spot, T+1, T+2
    quoted_at = Column(DateTime(timezone=True), nullable=False)
    source_type = Column(String(20), default="AUTOMATIC")  # AUTOMATIC or MANUAL
    operator = Column(String(50), default="system")
    verified = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

class CoimbatoreRate(Base):
    __tablename__ = "coimbatore_rates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    rate_date = Column(Date, nullable=False, default=date.today)
    gold_22k_per_gram = Column(Numeric(12, 2), nullable=False)
    gold_22k_per_8g = Column(Numeric(12, 2), nullable=False)
    gold_22k_coin_per_gram = Column(Numeric(12, 2), nullable=False)
    gold_18k_per_gram = Column(Numeric(12, 2), nullable=False)
    gold_22k_return_per_gram = Column(Numeric(12, 2), nullable=False)
    silver_per_gram = Column(Numeric(12, 2), nullable=False)
    silver_per_10g = Column(Numeric(12, 2), nullable=False)
    source_timestamp = Column(String(100), nullable=True)
    source_name = Column(String(100), default="Coimbatore Jewellers Association (CJA)")
    source_type = Column(String(20), default="AUTOMATIC")  # AUTOMATIC or MANUAL
    operator = Column(String(50), default="system")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

class RateAuditLog(Base):
    __tablename__ = "rate_audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    category = Column(String(50), nullable=False)  # COIMBATORE_CJA, PHYSICAL_BULLION, MJDTA, BJ_SELLING
    product_name = Column(String(100), nullable=False)
    old_value = Column(Numeric(14, 2), nullable=True)
    new_value = Column(Numeric(14, 2), nullable=False)
    source_type = Column(String(20), default="AUTOMATIC")  # AUTOMATIC or MANUAL
    source_name = Column(String(100), nullable=False)
    operator = Column(String(50), default="system")
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

class PriceAlert(Base):
    __tablename__ = "price_alerts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(String(100), nullable=True, index=True)
    instrument = Column(String(50), nullable=False)
    target_price = Column(Numeric(14, 4), nullable=False)
    condition = Column(String(10), nullable=False)  # ABOVE or BELOW
    is_active = Column(Boolean, default=True)
    triggered_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

class Purchase(Base):
    __tablename__ = "purchases"

    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(String(100), nullable=True, index=True)
    metal = Column(String(20), nullable=False)
    purity = Column(String(20), nullable=False)
    weight_grams = Column(Numeric(10, 4), nullable=False)
    rate_per_gram = Column(Numeric(12, 2), nullable=False)
    making_charges = Column(Numeric(10, 2), default=Decimal("0.0"))
    gst_percent = Column(Numeric(5, 2), default=Decimal("3.00"))
    total_amount = Column(Numeric(14, 2), nullable=False)
    bill_number = Column(String(50), nullable=True)
    purchase_date = Column(Date, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

class SellingRateConfig(Base):
    __tablename__ = "selling_rate_configs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    metal = Column(String(20), nullable=False)  # GOLD, SILVER
    purity = Column(String(20), nullable=False)  # 24K, 22K, 18K, 999
    base_spread_inr = Column(Numeric(12, 2), default=Decimal("0.0"))  # Dealer addition per 10g or 1kg
    making_charge_percent = Column(Numeric(5, 2), default=Decimal("8.0"))  # Default retail making %
    wastage_percent = Column(Numeric(5, 2), default=Decimal("0.0"))
    gst_percent = Column(Numeric(5, 2), default=Decimal("3.0"))  # India standard GST
    is_active = Column(Boolean, default=True)
    updated_by = Column(String(50), default="admin")
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    __table_args__ = (
        UniqueConstraint("metal", "purity", name="uq_selling_metal_purity"),
    )

class AiPrediction(Base):
    __tablename__ = "ai_predictions"

    id = Column(IdBigInt, primary_key=True, autoincrement=True)
    instrument = Column(String(50), nullable=False, index=True)
    market_category = Column(String(50), nullable=False)  # INDIAN_SPOT, GLOBAL_SPOT, COIMBATORE_CJA, MCX_FUTURES
    current_price = Column(Numeric(14, 4), nullable=False)
    predicted_direction = Column(String(20), nullable=False)  # BULLISH, BEARISH, NEUTRAL
    prob_increase = Column(Numeric(6, 4), nullable=False)
    prob_decrease = Column(Numeric(6, 4), nullable=False)
    prob_stable = Column(Numeric(6, 4), nullable=False)
    estimated_low = Column(Numeric(14, 4), nullable=False)
    estimated_high = Column(Numeric(14, 4), nullable=False)
    expected_pct_change = Column(Numeric(6, 4), nullable=False)
    horizon = Column(String(10), nullable=False)  # 1H, 24H, 7D
    prediction_time = Column(DateTime(timezone=True), default=utc_now, index=True)
    target_time = Column(DateTime(timezone=True), nullable=False, index=True)
    model_version = Column(String(50), default="v1.0-RF-Ensemble")
    contributing_factors = Column(Text, nullable=True)  # JSON serialized list of factors
    actual_future_price = Column(Numeric(14, 4), nullable=True)
    actual_direction = Column(String(20), nullable=True)
    prediction_result = Column(String(20), default="PENDING")  # ACCURATE, INACCURATE, PENDING
    created_at = Column(DateTime(timezone=True), default=utc_now)

class AiModelMetric(Base):
    __tablename__ = "ai_model_metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    model_name = Column(String(100), nullable=False)
    model_version = Column(String(50), nullable=False)
    horizon = Column(String(10), nullable=False)  # 1H, 24H, 7D
    accuracy = Column(Numeric(6, 4), nullable=False)
    precision = Column(Numeric(6, 4), nullable=False)
    recall = Column(Numeric(6, 4), nullable=False)
    f1_score = Column(Numeric(6, 4), nullable=False)
    mae = Column(Numeric(14, 4), nullable=False)
    rmse = Column(Numeric(14, 4), nullable=False)
    sample_size = Column(Integer, default=0)
    updated_at = Column(DateTime(timezone=True), default=utc_now)

class BusinessProfile(Base):
    __tablename__ = "business_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    brand_name = Column(String(100), default="BJ JEWELLERS")
    registered_name = Column(String(200), default="BALAMURUGAN JEWEL MANUFACTURERS")
    business_type = Column(String(100), default="Gold Ornaments Manufacturers")
    established_year = Column(Integer, default=2010)
    enterprise_classification = Column(String(100), default="Micro Enterprise")
    major_activity = Column(String(100), default="Manufacturing")
    date_of_incorporation = Column(Date, default=date(2010, 4, 1))
    date_of_commencement = Column(Date, default=date(2010, 4, 1))
    udyam_registration_date = Column(Date, default=date(2021, 1, 19))
    nic_code = Column(String(50), default="32111")
    industry = Column(String(100), default="Jewellery Manufacturing")
    udyam_registration_number = Column(String(100), default="UDYAM-TN-03-0020333")
    address_line1 = Column(String(255), default="No. 519, Near Murugan Temple, Sukrawarpettai, Gandhi Park")
    city = Column(String(100), default="Coimbatore")
    state = Column(String(100), default="Tamil Nadu")
    country = Column(String(100), default="India")
    phone1 = Column(String(20), default="+91 9994911233")
    phone2 = Column(String(20), default="+91 8825425541")
    email = Column(String(100), default="chandrubpersonal@gmail.com")
    whatsapp = Column(String(20), default="+91 8825425541")
    official_udyam_url = Column(String(255), default="https://udyamregistration.gov.in/")
    updated_at = Column(DateTime(timezone=True), default=utc_now)


# =========================================================================
# PRIVATE DISTRIBUTION, DEVICE AUTHORIZATION, RELEASES & SECURITY LOGS
# =========================================================================

class AuthorizedDevice(Base):
    __tablename__ = "authorized_devices"

    id = Column(IdBigInt, primary_key=True, autoincrement=True)
    device_id = Column(String(100), unique=True, nullable=False, index=True)
    device_label = Column(String(100), nullable=True)
    public_key = Column(Text, nullable=True)
    status = Column(String(20), default="ACTIVE", index=True)  # ACTIVE, REVOKED
    app_version = Column(String(20), nullable=True)
    android_version = Column(String(20), nullable=True)
    activated_at = Column(DateTime(timezone=True), default=utc_now)
    last_seen_at = Column(DateTime(timezone=True), default=utc_now)
    revoked_at = Column(DateTime(timezone=True), nullable=True)
    revocation_reason = Column(String(255), nullable=True)

class ActivationCode(Base):
    __tablename__ = "activation_codes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(32), unique=True, nullable=False, index=True)
    device_label = Column(String(100), nullable=True)
    is_used = Column(Boolean, default=False, index=True)
    used_by_device_id = Column(String(100), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    used_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

class DownloadInvitation(Base):
    __tablename__ = "download_invitations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    token = Column(String(64), unique=True, nullable=False, index=True)
    recipient_name = Column(String(100), nullable=True)
    download_count = Column(Integer, default=0)
    max_downloads = Column(Integer, default=5)
    is_revoked = Column(Boolean, default=False)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

class AppRelease(Base):
    __tablename__ = "app_releases"

    id = Column(Integer, primary_key=True, autoincrement=True)
    version_name = Column(String(20), nullable=False)
    version_code = Column(Integer, unique=True, nullable=False, index=True)
    release_notes = Column(Text, nullable=False)
    apk_filename = Column(String(255), nullable=False)
    apk_sha256 = Column(String(64), nullable=False)
    apk_size_bytes = Column(BigInteger, nullable=False)
    signing_cert_fingerprint = Column(String(100), nullable=False)
    min_supported_version = Column(Integer, default=1)
    is_critical = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    manifest_signature = Column(Text, nullable=False)
    release_date = Column(DateTime(timezone=True), default=utc_now)

class SecurityAuditLog(Base):
    __tablename__ = "security_audit_logs"

    id = Column(IdBigInt, primary_key=True, autoincrement=True)
    event_type = Column(String(50), nullable=False, index=True)
    device_id = Column(String(100), nullable=True, index=True)
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(String(255), nullable=True)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, index=True)

class AdminUser(Base):
    __tablename__ = "admin_users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), default="OWNER")
    last_login = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)



