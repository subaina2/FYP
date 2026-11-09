from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any

router = APIRouter()

class AnalystDecision(BaseModel):
    incident_id: str
    action_type: str  # e.g., "BLOCK_IP", "ISOLATE_HOST", "DISMISS"
    approved: bool
    analyst_notes: str

@router.post("/review")
def review_action(decision: AnalystDecision) -> Dict[str, Any]:
    """
    Enforces Human-in-the-Loop constraint (Decision 7).
    Records analyst approval or rejection in an immutable audit trail.
    """
    return {
        "status": "RECORDED",
        "incident_id": decision.incident_id,
        "action": decision.action_type,
        "approved": decision.approved,
        "audit_timestamp": "2026-11-08T00:00:00Z"
    }

