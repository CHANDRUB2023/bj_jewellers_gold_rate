import psycopg

def setup():
    with psycopg.connect("host=localhost port=5432 user=postgres dbname=postgres", autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT usename FROM pg_user;")
            users = [row[0] for row in cur.fetchall()]
            if "bj_app" not in users:
                cur.execute("CREATE USER bj_app WITH PASSWORD 'bj_secure_pass_2026';")
                print("Created user bj_app!")
            else:
                cur.execute("ALTER USER bj_app WITH PASSWORD 'bj_secure_pass_2026';")
                print("Updated user bj_app password!")
            cur.execute("GRANT ALL PRIVILEGES ON DATABASE bj_jewellers TO bj_app;")
            print("Granted privileges on bj_jewellers to bj_app.")

    # In bj_jewellers database, grant schema permissions
    with psycopg.connect("host=localhost port=5432 user=postgres dbname=bj_jewellers", autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute("GRANT ALL ON SCHEMA public TO bj_app;")
            cur.execute("GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO bj_app;")
            cur.execute("GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO bj_app;")
            cur.execute("ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO bj_app;")
            cur.execute("ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO bj_app;")
            print("Schema privileges granted on bj_jewellers public schema.")

if __name__ == "__main__":
    setup()
