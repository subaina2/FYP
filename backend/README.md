# SENTRA Backend (FastAPI)

RESTful API backend for the **SENTRA Autonomous AI Security Analyst**.

## Modules & Endpoints
- `/api/detection`: ML inference & model performance metrics.
- `/api/incidents`: Correlated temporal attack graphs (NetworkX).
- `/api/reports`: Grounded RAG incident summaries and hallucination verification.
- `/api/actions`: Human-in-the-loop analyst action approvals and audit trail.

## Running the Backend

```bash
# Activate your python environment
uvicorn backend.main:app --reload --port 8000
```

Interactive API documentation (Swagger UI) is available at: `http://localhost:8000/docs`.

