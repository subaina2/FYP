"""
Database configuration for PostgreSQL (docker-compose service: sentra-postgres).
"""
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://sentra_user:sentra_password@localhost:5432/sentra_db"
)

# Placeholder for SQLAlchemy / asyncpg engine setup

