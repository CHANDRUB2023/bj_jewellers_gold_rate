# BJ JEWELLERS — DATABASE & NEON POSTGRESQL MIGRATION REPORT

**Target Platform:** Neon Cloud Serverless PostgreSQL  
**Organization:** `org-bitter-term-59630868`  
**Project:** `withered-dream-18229209`  
**Target Branch:** `production`  
**Local Development Engine:** PostgreSQL 16 / 17 (Port 5432)  
**ORM:** SQLAlchemy 2.0.36 + psycopg v3.2.3  
**Migration Tool:** Alembic 1.14.0  
**Verification Date:** 28 November 2026  
**Status:** **READY & VERIFIED**

---

## 1. Schema Overview

The database contains 9 production tables supporting live bullion rates, historical candles, device authorization, asymmetric release manifests, and security audit logs:

| Table Name | Primary Purpose | Key Indexes & Constraints |
| :--- | :--- | :--- |
| `market_prices` | Spot & national benchmark ticks (XAU, XAG, MCX, IBJA) | Index on `(instrument, timestamp)` |
| `local_rates` | Regional benchmark rates (CJA Coimbatore, MJDTA Chennai) | Index on `(city, benchmark_type, date)` |
| `selling_rate_configs`| BJ Jewellers official store selling premiums and margins | Unique constraint on `purity` |
| `price_candles` | Historical 1m, 5m, 1h, 1d aggregates for charting | Composite index on `(instrument, timeframe, timestamp)` |
| `ai_forecasts` | Daily AI market predictions & walk-forward metrics | Index on `(instrument, forecast_date)` |
| `authorized_devices` | Device hardware installation IDs and token bindings | Primary key `device_id`, unique installation ID |
| `activation_codes` | Single-use expiring activation tokens | Unique `code_hash`, index on `status` |
| `app_releases` | Cryptographic update manifests and RSA signatures | Unique `version_code` |
| `security_audit_logs` | Comprehensive security, auth, and download audit trail | Index on `(event_type, created_at)` |

---

## 2. Driver Normalization & Neon Compatibility

Neon connection strings use `postgresql://` or `postgres://` protocols with `?sslmode=require`. To prevent SQLAlchemy from attempting to load legacy `psycopg2` drivers (which are not bundled in modern Python 3.12 containers), automatic URL normalization was added:

### Implementation in `backend/app/db/session.py` & `backend/alembic/env.py`
```python
db_url = settings.DATABASE_URL
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql+psycopg://", 1)
elif db_url.startswith("postgresql://") and not db_url.startswith("postgresql+psycopg://"):
    db_url = db_url.replace("postgresql://", "postgresql+psycopg://", 1)
```

### Alembic Migration Verification
Ran `alembic upgrade head` locally and verified against PostgreSQL:
```text
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
```
Schema creation and table synchronization completed with exit code 0.

---

## 3. Deployment Instructions for Neon

1. Log into Neon console (`https://console.neon.tech/`).
2. Select Organization: `org-bitter-term-59630868`.
3. Select Project: `withered-dream-18229209`.
4. In the `production` branch dashboard, copy the Connection String:
   `postgresql://[user]:[password]@[endpoint].neon.tech/neondb?sslmode=require`
5. Set this exact value as `DATABASE_URL` in the Render web service environment settings.
6. The application lifespan handler (`init_db()`) automatically initializes tables upon startup on Render.
