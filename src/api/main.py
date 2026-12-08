"""
=============================================================================
SENTRA: FastAPI Backend Application
=============================================================================
Provides REST endpoints for:
  - Authentication (Analyst signup, login, session profile)
  - Dual Detection Engine (Isolation Forest + XGBoost inference & metrics)
  - Multi-Stage Incidents & Graph Visualization
  - Human-in-the-Loop Actions & Audit Log
  - Grounded RAG Incident Reporting & Verification
=============================================================================
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import auth, detection, incidents, reports, actions

app = FastAPI(
    title="SENTRA AI Security Analyst API",
    description="Autonomous Cybersecurity Analyst REST API for intrusion detection, incident correlation, and human-in-the-loop decisions.",
    version="1.0.0"
)

# Enable CORS for React Frontend (Vite on :5173 or Create-React-App on :3000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Modular Routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(detection.router, prefix="/api/detection", tags=["Detection"])
app.include_router(incidents.router, prefix="/api/incidents", tags=["Incidents & Graph"])
app.include_router(actions.router, prefix="/api/actions", tags=["Analyst Actions"])
app.include_router(reports.router, prefix="/api/reports", tags=["Reporting & RAG"])


@app.get("/")
def root():
    return {
        "project": "SENTRA",
        "status": "online",
        "docs_url": "/docs"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "models_ready": True
    }
