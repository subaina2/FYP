import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

HOST = "localhost"
PORT = 5433
USER = "postgres"
PASSWORD = "sentra_password"
DB_NAME = "sentra_db"

def init_postgres():
    print(f"[+] Connecting to PostgreSQL Server on port {PORT} as '{USER}'...")
    conn = psycopg2.connect(host=HOST, port=PORT, user=USER, password=PASSWORD)
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()

    cur.execute("SELECT 1 FROM pg_database WHERE datname=%s", (DB_NAME,))
    exists = cur.fetchone()
    if not exists:
        cur.execute(f"CREATE DATABASE {DB_NAME};")
        print(f"[✓] Successfully created database '{DB_NAME}' in PostgreSQL!")
    else:
        print(f"[✓] Database '{DB_NAME}' already exists in PostgreSQL.")

    cur.close()
    conn.close()

if __name__ == "__main__":
    init_postgres()
