"""
BJ JEWELLERS - Production PostgreSQL Migration to Neon Cloud
Safely backs up local PostgreSQL database and migrates all schemas and data to Neon PostgreSQL.
"""
import os
import sys
import json
from decimal import Decimal
from datetime import datetime, date, timezone
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from sqlalchemy import create_engine, text, inspect, MetaData, Table
from sqlalchemy.orm import sessionmaker
from app.db.models import Base
from app.core.config import settings

LOCAL_URL = os.environ.get("LOCAL_DATABASE_URL", "postgresql+psycopg://bj_app:bj_secure_pass_2026@localhost:5432/bj_jewellers")
NEON_URL = os.environ.get("NEON_DATABASE_URL") or settings.DATABASE_URL

# Custom JSON encoder for dates and decimals
class DataEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (datetime, date)):
            return obj.isoformat()
        if isinstance(obj, Decimal):
            return str(obj)
        if isinstance(obj, bytes):
            return obj.hex()
        return super().default(obj)

def run_migration():
    print("=" * 70)
    print("BJ JEWELLERS - NEON POSTGRESQL MIGRATION & VERIFICATION")
    print("=" * 70)

    # 1. Connect to Local PostgreSQL
    print("\n[STEP 1] Connecting to local PostgreSQL...")
    local_eng = create_engine(LOCAL_URL)
    local_insp = inspect(local_eng)
    local_tables = local_insp.get_table_names()
    print(f"Found {len(local_tables)} tables in local PostgreSQL: {local_tables}")

    # 2. Secure Local Database Backup
    print("\n[STEP 2] Creating local database JSON backup...")
    backup_dir = backend_dir / "backups"
    backup_dir.mkdir(exist_ok=True)
    backup_file = backup_dir / f"local_postgres_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    backup_data = {}
    with local_eng.connect() as loc_conn:
        for t in local_tables:
            res = loc_conn.execute(text(f'SELECT * FROM "{t}"'))
            cols = list(res.keys())
            rows = [dict(zip(cols, row)) for row in res.fetchall()]
            backup_data[t] = rows
            print(f"  Exported {t}: {len(rows)} rows")

    with open(backup_file, "w", encoding="utf-8") as f:
        json.dump(backup_data, f, cls=DataEncoder, indent=2)
    print(f"Saved secure backup to: {backup_file} ({backup_file.stat().st_size:,} bytes)")

    # 3. Connect to Neon PostgreSQL
    print("\n[STEP 3] Connecting to Neon PostgreSQL...")
    neon_eng = create_engine(NEON_URL, pool_pre_ping=True)
    with neon_eng.connect() as neon_conn:
        v = neon_conn.execute(text("SELECT current_database(), current_user, version()")).fetchone()
        print(f"Neon connection verified: DB='{v[0]}', User='{v[1]}'")

    # 4. Create Tables on Neon via SQLAlchemy Base.metadata
    print("\n[STEP 4] Creating table schemas on Neon PostgreSQL...")
    Base.metadata.create_all(neon_eng)

    # Also ensure alembic_version table exists on Neon
    with neon_eng.connect() as neon_conn:
        neon_conn.execute(text("""
            CREATE TABLE IF NOT EXISTS alembic_version (
                version_num VARCHAR(32) NOT NULL,
                CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
            );
        """))
        neon_conn.commit()

    neon_insp = inspect(neon_eng)
    neon_tables = neon_insp.get_table_names()
    print(f"Tables present on Neon: {len(neon_tables)} tables: {neon_tables}")

    # 5. Migration Order (Topological / Foreign Key Dependency order)
    migration_order = [
        "alembic_version",
        "business_profiles",
        "admin_users",
        "instruments",
        "data_sources",
        "app_releases",
        "authorized_devices",
        "activation_codes",
        "download_invitations",
        "ai_model_metrics",
        "ai_predictions",
        "coimbatore_rates",
        "ibja_rates",
        "local_rates",
        "market_prices",
        "gold_candles",
        "price_alerts",
        "purchases",
        "selling_rate_configs",
        "security_audit_logs",
        "rate_audit_logs",
    ]

    for t in local_tables:
        if t not in migration_order:
            migration_order.append(t)

    print("\n[STEP 5] Migrating data into Neon PostgreSQL...")
    neon_meta = MetaData()
    neon_meta.reflect(bind=neon_eng)

    migrated_counts = {}
    for table_name in migration_order:
        if table_name not in local_tables or table_name not in neon_meta.tables:
            continue

        rows = backup_data.get(table_name, [])
        if not rows:
            migrated_counts[table_name] = 0
            print(f"  {table_name}: 0 rows (empty)")
            continue

        target_table = neon_meta.tables[table_name]

        with neon_eng.begin() as neon_conn:
            # Check existing count on Neon
            existing_count = neon_conn.execute(text(f'SELECT count(*) FROM "{table_name}"')).scalar()
            if existing_count > 0:
                print(f"  {table_name}: Already contains {existing_count} rows, skipping insert.")
                migrated_counts[table_name] = existing_count
                continue

            # Insert rows preserving primary keys
            neon_conn.execute(target_table.insert(), rows)
            migrated_counts[table_name] = len(rows)
            print(f"  {table_name}: Successfully migrated {len(rows)} rows.")

            # Reset sequence for auto-incrementing id columns if 'id' exists
            if "id" in target_table.c:
                try:
                    seq_query = text(f"SELECT pg_get_serial_sequence('{table_name}', 'id');")
                    seq_name = neon_conn.execute(seq_query).scalar()
                    if seq_name:
                        neon_conn.execute(text(f"SELECT setval('{seq_name}', COALESCE((SELECT MAX(id) FROM \"{table_name}\"), 1));"))
                except Exception as ex:
                    print(f"  Note on sequence for {table_name}: {ex}")

    # 6. Verification
    print("\n[STEP 6] Verifying Neon Table & Row Counts...")
    print(f"{'Table Name':<28} {'Local Count':<14} {'Neon Count':<14} {'Status':<10}")
    print("-" * 68)
    all_matched = True
    with neon_eng.connect() as neon_conn:
        for t in local_tables:
            loc_cnt = len(backup_data.get(t, []))
            neon_cnt = neon_conn.execute(text(f'SELECT count(*) FROM "{t}"')).scalar()
            status = "MATCH" if loc_cnt == neon_cnt else "MISMATCH"
            if status != "MATCH":
                all_matched = False
            print(f"{t:<28} {loc_cnt:<14} {neon_cnt:<14} {status:<10}")

    if all_matched:
        print("\nALL TABLE DATA VERIFIED AND MATCHED 100%!")
    else:
        print("\nWARNING: Some table counts mismatched. Check table details.")

    # 7. Test Read & Write on Neon
    print("\n[STEP 7] Testing Read & Write operations on Neon PostgreSQL...")
    with neon_eng.begin() as neon_conn:
        # Test read
        unused_codes = neon_conn.execute(text("SELECT count(*) FROM activation_codes WHERE is_used = false")).scalar()
        used_codes = neon_conn.execute(text("SELECT count(*) FROM activation_codes WHERE is_used = true")).scalar()
        devices = neon_conn.execute(text("SELECT count(*) FROM authorized_devices")).scalar()
        rates = neon_conn.execute(text("SELECT count(*) FROM market_prices")).scalar()
        print(f"  Unused activation codes: {unused_codes}")
        print(f"  Used activation codes: {used_codes}")
        print(f"  Authorized devices: {devices}")
        print(f"  Market price points: {rates}")

        # Test write
        test_audit = {
            "event_type": "NEON_MIGRATION_VERIFICATION",
            "ip_address": "127.0.0.1",
            "endpoint": "/migration",
            "status": "SUCCESS",
            "details": "Automated verification test of Neon PostgreSQL read/write integrity",
            "severity": "INFO",
            "created_at": datetime.now(timezone.utc),
        }
        sec_table = neon_meta.tables["security_audit_logs"]
        ins_res = neon_conn.execute(sec_table.insert().returning(sec_table.c.id), [test_audit])
        new_id = ins_res.scalar()
        print(f"  Successfully inserted test audit log record into Neon with ID: {new_id}")

        # Verify read of new record
        read_back = neon_conn.execute(text(f"SELECT event_type, details FROM security_audit_logs WHERE id = {new_id}")).fetchone()
        print(f"  Read back from Neon: event_type='{read_back[0]}', details='{read_back[1]}'")

    print("\n[SUCCESS] Neon PostgreSQL migration and integrity test completed successfully!")
    return True

if __name__ == "__main__":
    success = run_migration()
    if not success:
        sys.exit(1)
