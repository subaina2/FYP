"""
=============================================================================
SENTRA: Database Architecture & SQLAlchemy ORM Models
=============================================================================
Provides:
  - Smart Dual-Mode Database Engine:
    Connects to PostgreSQL (DATABASE_URL) if available;
    automatically falls back to SQLite (sqlite:///./sentra.db) if PostgreSQL
    service is not running, ensuring 100% demo reliability.
  - ORM Models:
      1. User: SOC Analyst accounts (authentication & RBAC).
      2. Incident: Correlated multi-stage security incidents with SHAP attribution.
      3. ActionAudit: Immutable record of human-in-the-loop decisions (Approved/Rejected).
      4. DetectionSummary: Ingested telemetry metrics, attack distribution & posture.
=============================================================================
"""

import os
import hashlib
import json
from datetime import datetime, timezone
from dotenv import load_dotenv

# Load .env file automatically
load_dotenv()

from sqlalchemy import (
    create_engine, Column, Integer, String, Float, Text, DateTime, ForeignKey
)
from sqlalchemy.orm import declarative_base, sessionmaker, scoped_session

Base = declarative_base()

# Database Connection URL Resolution
# Default: Try PostgreSQL (Port 5433 or 5432); fallback to local SQLite
PG_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:sentra_password@localhost:5433/sentra_db"
)
SQLITE_URL = "sqlite:///./sentra.db"

engine = None
active_db_type = "sqlite"

# Smart Database Initialization
try:
    # Try PostgreSQL first if psycopg2 or driver is installed
    test_engine = create_engine(PG_URL, pool_pre_ping=True)
    with test_engine.connect() as conn:
        engine = test_engine
        active_db_type = "postgresql"
        print(f"[SENTRA DB] Successfully connected to PostgreSQL: {PG_URL.split('@')[-1]}")
except Exception as e:
    # Seamlessly fallback to SQLite
    engine = create_engine(
        SQLITE_URL,
        connect_args={"check_same_thread": False}
    )
    active_db_type = "sqlite"
    print(f"[SENTRA DB] PostgreSQL not active ({e.__class__.__name__}). Using local SQLite: {SQLITE_URL}")

SessionLocal = scoped_session(sessionmaker(autocommit=False, autoflush=False, bind=engine))


# =============================================================================
# Database Models
# =============================================================================

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(100), default="Security Analyst")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    @staticmethod
    def hash_password(password: str) -> str:
        """Secure PBKDF2-HMAC-SHA256 password hashing with salt."""
        salt = b"sentra_ai_analyst_salt_2026"
        key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100000)
        return key.hex()

    def verify_password(self, password: str) -> bool:
        return self.hashed_password == self.hash_password(password)


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(String(50), primary_key=True, index=True)  # e.g., "INC-2026-001"
    title = Column(String(255), nullable=False)
    severity = Column(String(20), nullable=False)  # CRITICAL, HIGH, MEDIUM, LOW
    attack_type = Column(String(50), nullable=False)  # DOS, PORT_SCAN, BRUTE_FORCE, etc.
    source_ip = Column(String(50), nullable=False)
    destination_ip = Column(String(50), default="192.168.10.50")
    event_count = Column(Integer, default=1)
    status = Column(String(50), default="AWAITING_APPROVAL")  # OPEN, AWAITING_APPROVAL, MITIGATED, REJECTED
    mitre_technique = Column(String(100), nullable=False)  # e.g., "T1498 - Network Denial of Service"
    shap_features = Column(Text, nullable=True)  # JSON string of top contributing features
    recommended_action = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class ActionAudit(Base):
    __tablename__ = "actions_audit"

    id = Column(Integer, primary_key=True, index=True)
    action_id = Column(String(50), unique=True, index=True)  # e.g., "ACT-2026-001"
    incident_id = Column(String(50), nullable=False)
    recommended_action = Column(String(255), nullable=False)
    decision = Column(String(20), nullable=False)  # APPROVED or REJECTED
    analyst_name = Column(String(255), nullable=False)
    analyst_email = Column(String(255), nullable=False)
    notes = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class DetectionSummary(Base):
    __tablename__ = "detection_summary"

    id = Column(Integer, primary_key=True, index=True)
    total_events = Column(Integer, default=0)
    anomalies_flagged = Column(Integer, default=0)
    open_incidents_count = Column(Integer, default=0)
    awaiting_approval_count = Column(Integer, default=0)
    dos_count = Column(Integer, default=0)
    port_scan_count = Column(Integer, default=0)
    botnet_count = Column(Integer, default=0)
    brute_force_count = Column(Integer, default=0)
    web_attack_count = Column(Integer, default=0)
    security_posture_score = Column(Integer, default=100)
    posture_label = Column(String(50), default="Good standing")
    posture_message = Column(String(255), default="No critical threats detected")
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


# Create all tables on startup
Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI database dependency yields a scoped session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
