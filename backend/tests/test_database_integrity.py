import os
import json
import pytest
from sqlalchemy import inspect
from app.db.session import SessionLocal, engine

def test_all_21_database_tables_exist():
    inspector = inspect(engine)
    existing_tables = set(inspector.get_table_names())

    required_tables = {
        'activation_codes',
        'admin_users',
        'ai_model_metrics',
        'ai_predictions',
        'alembic_version',
        'app_releases',
        'authorized_devices',
        'business_profiles',
        'coimbatore_rates',
        'data_sources',
        'download_invitations',
        'gold_candles',
        'ibja_rates',
        'instruments',
        'local_rates',
        'market_prices',
        'price_alerts',
        'purchases',
        'rate_audit_logs',
        'security_audit_logs',
        'selling_rate_configs',
    }
    missing = required_tables - existing_tables
    assert not missing, f"Missing required database tables: {missing}"
    assert len(existing_tables) >= 21

def test_backup_json_integrity():
    backup_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
        "backups",
        "db_backup_pre_audit.json",
    )
    assert os.path.exists(backup_path), f"Database backup not found at {backup_path}"

    with open(backup_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert "business_profiles" in data
    assert "market_prices" in data
    assert len(data.keys()) >= 15
