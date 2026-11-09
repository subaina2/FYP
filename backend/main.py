"""
Top-level entrypoint for SENTRA FastAPI Backend.
Run via:
    uvicorn backend.main:app --reload --port 8000
or:
    uvicorn src.api.main:app --reload --port 8000
"""
from src.api.main import app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)

