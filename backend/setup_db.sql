-- =========================================================================
-- BJ JEWELLERS POSTGRESQL DATABASE & ROLE SETUP SCRIPT
-- Run in pgAdmin 4 (Query Tool) or psql
-- =========================================================================

-- 1. Create Dedicated Least-Privilege Application Role (if not exists)
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'bj_app') THEN
        CREATE ROLE bj_app WITH LOGIN PASSWORD 'bj_secure_password_2026';
    END IF;
END
$$;

-- 2. Create bj_jewellers Database (Run separately if connected to maintenance db 'postgres')
-- CREATE DATABASE bj_jewellers OWNER bj_app ENCODING 'UTF8';

-- Connect to bj_jewellers: \c bj_jewellers

-- Grant permissions to bj_app
GRANT ALL PRIVILEGES ON DATABASE bj_jewellers TO bj_app;
GRANT ALL ON SCHEMA public TO bj_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO bj_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO bj_app;

-- 3. Schema Definitions
CREATE TABLE IF NOT EXISTS data_sources (
    id SERIAL PRIMARY KEY,
    code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    base_url VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS instruments (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(50) UNIQUE NOT NULL,       -- e.g. XAU/USD, XAG/USD, GOLD_24K_INR
    metal VARCHAR(20) NOT NULL,               -- GOLD, SILVER, PLATINUM
    purity VARCHAR(20) NOT NULL,              -- 24K, 22K, 18K, 999, 925
    unit VARCHAR(20) NOT NULL,                -- troy_ounce, gram, kg
    currency VARCHAR(10) NOT NULL,            -- USD, INR
    description TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS market_prices (
    id BIGSERIAL PRIMARY KEY,
    instrument VARCHAR(50) NOT NULL,
    provider VARCHAR(50) NOT NULL,
    market_type VARCHAR(50) NOT NULL,         -- GLOBAL_SPOT, IBJA_BENCHMARK, LOCAL_DEALER
    currency VARCHAR(10) NOT NULL,
    unit VARCHAR(20) NOT NULL,
    price NUMERIC(14, 4) NOT NULL,
    bid NUMERIC(14, 4),
    ask NUMERIC(14, 4),
    change_value NUMERIC(14, 4),
    change_percent NUMERIC(8, 4),
    is_indicative BOOLEAN DEFAULT FALSE,
    is_stale BOOLEAN DEFAULT FALSE,
    source_timestamp TIMESTAMPTZ NOT NULL,
    received_timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_market_prices_inst_time ON market_prices (instrument, source_timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_market_prices_provider ON market_prices (provider);

CREATE TABLE IF NOT EXISTS gold_candles (
    id BIGSERIAL PRIMARY KEY,
    instrument VARCHAR(50) NOT NULL,
    interval VARCHAR(10) NOT NULL,            -- 1m, 5m, 15m, 1h, 1d, 1w
    candle_start TIMESTAMPTZ NOT NULL,
    candle_end TIMESTAMPTZ NOT NULL,
    open_price NUMERIC(14, 4) NOT NULL,
    high_price NUMERIC(14, 4) NOT NULL,
    low_price NUMERIC(14, 4) NOT NULL,
    close_price NUMERIC(14, 4) NOT NULL,
    volume NUMERIC(14, 2) DEFAULT 0,
    is_sampled BOOLEAN DEFAULT FALSE,
    sample_count INT DEFAULT 1,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_instrument_interval_time UNIQUE (instrument, interval, candle_start)
);

CREATE INDEX IF NOT EXISTS idx_gold_candles_inst_interval ON gold_candles (instrument, interval, candle_start DESC);

CREATE TABLE IF NOT EXISTS ibja_rates (
    id SERIAL PRIMARY KEY,
    rate_date DATE NOT NULL,
    session VARCHAR(10) NOT NULL,             -- AM or PM
    metal VARCHAR(20) NOT NULL,
    purity VARCHAR(20) NOT NULL,
    rate_per_10g NUMERIC(12, 2) NOT NULL,
    official_source VARCHAR(255) DEFAULT 'IBJA Published Daily Benchmark',
    verified_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT uq_ibja_date_session_purity UNIQUE (rate_date, session, purity)
);

CREATE TABLE IF NOT EXISTS local_rates (
    id SERIAL PRIMARY KEY,
    city VARCHAR(50) NOT NULL,                -- Chennai, Coimbatore, Madurai, Salem
    dealer_name VARCHAR(100) NOT NULL,
    metal VARCHAR(20) NOT NULL,
    purity VARCHAR(20) NOT NULL,
    buy_rate NUMERIC(12, 2) NOT NULL,
    sell_rate NUMERIC(12, 2) NOT NULL,
    unit VARCHAR(20) DEFAULT '10g',
    quoted_at TIMESTAMPTZ NOT NULL,
    verified BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS price_alerts (
    id SERIAL PRIMARY KEY,
    device_id VARCHAR(100),
    instrument VARCHAR(50) NOT NULL,
    target_price NUMERIC(14, 4) NOT NULL,
    condition VARCHAR(10) NOT NULL,           -- ABOVE or BELOW
    is_active BOOLEAN DEFAULT TRUE,
    triggered_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS purchases (
    id SERIAL PRIMARY KEY,
    device_id VARCHAR(100),
    metal VARCHAR(20) NOT NULL,
    purity VARCHAR(20) NOT NULL,
    weight_grams NUMERIC(10, 4) NOT NULL,
    rate_per_gram NUMERIC(12, 2) NOT NULL,
    making_charges NUMERIC(10, 2) DEFAULT 0,
    gst_percent NUMERIC(5, 2) DEFAULT 3.00,
    total_amount NUMERIC(14, 2) NOT NULL,
    bill_number VARCHAR(50),
    purchase_date DATE NOT NULL,
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
