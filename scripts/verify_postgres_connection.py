"""
=============================================================================
SENTRA: PostgreSQL Live Connection Verifier
=============================================================================
Usage:
    python scripts/verify_postgres_connection.py
=============================================================================
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

from sqlalchemy import create_engine, text

# Check connection string from env or default
PG_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:sentra_password@localhost:5433/sentra_db"
)

print("=" * 70)
print("🐘 SENTRA POSTGRESQL CONNECTION VERIFICATION")
print("=" * 70)
print(f"Target Connection URL: {PG_URL.split('@')[-1]}")

try:
    engine = create_engine(PG_URL, pool_pre_ping=True)
    with engine.connect() as conn:
        res = conn.execute(text("SELECT version();")).fetchone()
        db_name = conn.execute(text("SELECT current_database();")).fetchone()
        user_name = conn.execute(text("SELECT current_user;")).fetchone()
        
        print("\n[✓] SUCCESS: Connected to live PostgreSQL server!")
        print(f"  • Database Name:   {db_name[0]}")
        print(f"  • Connected User:  {user_name[0]}")
        print(f"  • Server Version:  {res[0].split(',')[0]}")

        # Check existing tables in public schema
        tables = conn.execute(text(
            "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';"
        )).fetchall()
        
        print(f"\n  • Tables in 'public' schema ({len(tables)} found):")
        for t in tables:
            print(f"      - {t[0]}")

except Exception as e:
    print("\n[X] FAILED TO CONNECT TO POSTGRESQL SERVER")
    print(f"Error Details: {e}")
    print("\nPossible Reasons & Next Steps:")
    print("  1. PostgreSQL service / Docker container is not running on port 5432.")
    print("     -> Run: 'docker compose up -d' OR start PostgreSQL Windows Service.")
    print("  2. Database 'sentra_db' or user 'sentra_user' does not exist yet.")
    print("  3. (Note: SENTRA's backend automatically uses local 'sentra.db' fallback in the meantime!)")

print("=" * 70)
