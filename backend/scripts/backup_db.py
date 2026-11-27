import os
import json
import psycopg

def backup_db():
    os.makedirs('backups', exist_ok=True)
    conn = psycopg.connect('postgresql://bj_app:bj_secure_pass_2026@localhost:5432/bj_jewellers')
    cur = conn.cursor()
    cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public'")
    tables = [r[0] for r in cur.fetchall()]
    print('Found tables:', tables)
    backup_data = {}
    for t in tables:
        cur.execute(f"SELECT * FROM {t}")
        cols = [desc[0] for desc in cur.description]
        rows = cur.fetchall()
        serialized_rows = []
        for r in rows:
            row_dict = {}
            for c, val in zip(cols, r):
                row_dict[c] = str(val) if val is not None else None
            serialized_rows.append(row_dict)
        backup_data[t] = serialized_rows
        print(f"Backed up {t}: {len(serialized_rows)} rows")

    backup_path = os.path.join('backups', 'db_backup_pre_audit.json')
    with open(backup_path, 'w', encoding='utf-8') as f:
        json.dump(backup_data, f, indent=2)
    print(f"Database backup completed successfully to {backup_path}")

if __name__ == '__main__':
    backup_db()
