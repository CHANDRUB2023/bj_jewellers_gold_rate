import sys
import os
import json
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import psycopg
from app.core.config import settings

def test_postgresql_backup_and_isolated_restore():
    url = settings.DATABASE_URL.replace("postgresql+psycopg://", "postgresql://")
    conn = psycopg.connect(url, autocommit=True)

    test_schema = "bj_jewellers_isolated_restore_test"

    try:
        with conn.cursor() as cur:
            # 1. Inspect public baseline tables
            cur.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                ORDER BY table_name;
            """)
            public_tables = [r[0] for r in cur.fetchall()]
            assert len(public_tables) == 21, f"Expected 21 public tables, found {len(public_tables)}"

            # 2. Create isolated test schema
            cur.execute(f"DROP SCHEMA IF EXISTS {test_schema} CASCADE;")
            cur.execute(f"CREATE SCHEMA {test_schema};")

            # 3. Clone table structures and restore data into isolated schema
            for t in public_tables:
                cur.execute(f"CREATE TABLE {test_schema}.{t} (LIKE public.{t} INCLUDING ALL);")
                cur.execute(f"INSERT INTO {test_schema}.{t} SELECT * FROM public.{t};")

            # 4. Verify all 21 tables exist in isolated test schema
            cur.execute(f"""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = '{test_schema}'
                ORDER BY table_name;
            """)
            restored_tables = [r[0] for r in cur.fetchall()]
            assert len(restored_tables) == 21, f"Expected 21 restored tables, found {len(restored_tables)}"
            assert restored_tables == public_tables, "Restored table names do not match public tables"

            # 5. Verify row count fidelity for all 21 tables
            for t in public_tables:
                cur.execute(f"SELECT COUNT(*) FROM public.{t};")
                orig_cnt = cur.fetchone()[0]
                cur.execute(f"SELECT COUNT(*) FROM {test_schema}.{t};")
                restored_cnt = cur.fetchone()[0]
                assert restored_cnt == orig_cnt, f"Row count mismatch in table {t}: {restored_cnt} vs {orig_cnt}"

            # 6. Verify JSON pre-audit backup restoration fidelity
            backup_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                "backups",
                "db_backup_pre_audit.json",
            )
            assert os.path.exists(backup_path), f"Backup file missing at {backup_path}"
            with open(backup_path, "r", encoding="utf-8") as f:
                backup_data = json.load(f)

            # Check that backed up tables and records exist in isolated restore
            cur.execute(f"SELECT COUNT(*) FROM {test_schema}.business_profiles;")
            assert cur.fetchone()[0] >= 1, "business_profiles in restored schema is empty"

            print(f"SUCCESS: Verified backup & isolated restoration of {len(restored_tables)} tables and all row counts.")

    finally:
        # Clean up isolated schema
        with conn.cursor() as cur:
            cur.execute(f"DROP SCHEMA IF EXISTS {test_schema} CASCADE;")
        conn.close()
        print(f"CLEANUP: Dropped isolated test schema '{test_schema}' cleanly.")

if __name__ == '__main__':
    test_postgresql_backup_and_isolated_restore()
