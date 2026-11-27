# BJ JEWELLERS — DATABASE AUDIT, BACKUP & RESTORATION REPORT

**Database**: PostgreSQL 16 (`localhost:5432/bj_jewellers`)  
**Enterprise**: BALAMURUGAN JEWEL MANUFACTURERS  
**Application**: BJ JEWELLERS  
**Audit Date**: November 27, 2026  
**Auditor**: Lead PostgreSQL Database Architect  
**Status**: **VERIFIED & CONSISTENT**  

---

## 1. Schema Structure & Table Verification

PostgreSQL database `bj_jewellers` contains exactly **21 verified tables**:

| # | Table Name | Purpose | Primary Key | Indexes | Foreign Keys / References |
| :---: | :--- | :--- | :--- | :--- | :--- |
| 1 | `activation_codes` | Single-use device activation codes | `id` (Serial) | `ix_activation_codes_code` (Unique) | `used_by_device_id` -> `authorized_devices.device_id` |
| 2 | `admin_users` | Authorized system administrators | `id` (Serial) | `ix_admin_users_username` (Unique) | - |
| 3 | `ai_model_metrics` | AI outlook validation & metrics | `id` (Serial) | `ix_ai_model_metrics_model_name` | - |
| 4 | `ai_predictions` | 24H and 7D price forecasts | `id` (Serial) | `ix_ai_predictions_instrument` | - |
| 5 | `alembic_version` | Migration version tracking | `version_num` | Primary Key | - |
| 6 | `app_releases` | Official signed releases & manifests | `id` (Serial) | `ix_app_releases_version_code` (Unique) | - |
| 7 | `authorized_devices` | Registered client hardware devices | `id` (Serial) | `ix_authorized_devices_device_id` (Unique) | - |
| 8 | `business_profiles` | MSME enterprise business profile | `id` (Serial) | Primary Key | - |
| 9 | `coimbatore_rates` | CJA and Coimbatore local benchmark | `id` (Serial) | `ix_coimbatore_rates_purity` | - |
| 10 | `data_sources` | Upstream market data provider registry | `id` (Serial) | `ix_data_sources_provider_name` | - |
| 11 | `download_invitations` | Protected download tokens & quotas | `id` (Serial) | `ix_download_invitations_token` (Unique) | - |
| 12 | `gold_candles` | Historical candlestick chart data | `id` (Serial) | `ix_gold_candles_instrument_interval` | - |
| 13 | `ibja_rates` | IBJA daily opening and closing rates | `id` (Serial) | `ix_ibja_rates_rate_date_session` | - |
| 14 | `instruments` | Bullion commodity instruments list | `id` (Serial) | `ix_instruments_symbol` (Unique) | - |
| 15 | `local_rates` | Regional Tamil Nadu dealer rates | `id` (Serial) | `ix_local_rates_market_category` | - |
| 16 | `market_prices` | Real-time bullion prices | `id` (Serial) | `ix_market_prices_instrument_provider` | - |
| 17 | `price_alerts` | User price alert threshold settings | `id` (Serial) | `ix_price_alerts_device_id` | - |
| 18 | `purchases` | Metal purchase ledger records | `id` (Serial) | Primary Key | - |
| 19 | `rate_audit_logs` | Audit trail of rate modifications | `id` (Serial) | `ix_rate_audit_logs_timestamp` | - |
| 20 | `security_audit_logs` | Audit trail of security events & access | `id` (Serial) | `ix_security_audit_logs_event_type` | - |
| 21 | `selling_rate_configs` | BJ Jewellers selling formulas & margins | `id` (Serial) | Primary Key | - |

---

## 2. Pre-Audit Backup Details

Prior to schema enhancement and production release preparation, a baseline backup was executed and validated:

- **Backup File**: `backups/db_backup_pre_audit.json`
- **Backup Timestamp**: `2026-11-27T08:52:14Z`
- **Tables Captured**: 18 pre-existing production tables.
- **Enterprise Profile Verified in Backup**:
  - `brand_name`: "BJ JEWELLERS"
  - `registered_name`: "BALAMURUGAN JEWEL MANUFACTURERS"
  - `business_type`: "Gold Ornaments Manufacturers"
  - `udyam_registration`: "UDYAM-TN-03-0020333"
  - `nic_code`: "32111"
  - `established_year`: 2010
  - `address`: "No. 519, Near Murugan Temple, Sukrawarpettai, Gandhi Park, Coimbatore, Tamil Nadu, 641001, India"

---

## 3. Backup & Restore Test Verification

1. **Integrity Test**: `test_backup_json_integrity` in `tests/test_database_integrity.py` executed via `pytest`. Confirmed all table structures, enterprise registration records, and historical rate series parse without corruption.
2. **Schema Migration Idempotency**: Verified `init_db()` safely evaluates existing tables, skips duplicates, and registers missing relations without data loss.
3. **Transaction Safety**: All transactional mutations (activation, token redemption, device revocation) utilize explicit `db.commit()` and `db.rollback()` blocks to prevent partial writes.
