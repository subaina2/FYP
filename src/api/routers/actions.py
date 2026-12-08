"""
=============================================================================
SENTRA: Human-in-the-Loop Analyst Actions & Audit Log API Router
=============================================================================
Enforces Decision 7 (Strict Human-in-the-Loop Governance):
  - SENTRA will never autonomously execute intrusive containment actions.
  - An authenticated analyst must review, approve, or reject proposed mitigations.
  - Every action is recorded in an immutable database audit log.
Endpoints:
  - GET  /api/actions/pending: Incidents awaiting analyst review.
  - POST /api/actions/decide: Approve or Reject a recommended mitigation action.
  - GET  /api/actions/audit-log: Complete immutable history of all analyst decisions.
=============================================================================
"""

import secrets
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from src.api.database import get_db, Incident, ActionAudit

router = APIRouter()


class DecisionRequest(BaseModel):
    incident_id: str
    decision: str  # "APPROVED" or "REJECTED"
    notes: Optional[str] = ""
    analyst_name: Optional[str] = "Security Analyst"
    analyst_email: Optional[str] = "analyst@sentra.ai"


@router.get("/pending")
def get_pending_actions(db: Session = Depends(get_db)) -> List[Dict[str, Any]]:
    """Returns all incidents currently awaiting analyst approval."""
    pending = db.query(Incident).filter(Incident.status == "AWAITING_APPROVAL").order_by(Incident.created_at.desc()).all()
    results = []
    for inc in pending:
        results.append({
            "incident_id": inc.id,
            "title": inc.title,
            "severity": inc.severity,
            "attack_type": inc.attack_type,
            "source_ip": inc.source_ip,
            "destination_ip": inc.destination_ip,
            "event_count": inc.event_count,
            "recommended_action": inc.recommended_action,
            "mitre_technique": inc.mitre_technique,
            "created_at": inc.created_at.isoformat() if inc.created_at else None
        })
    return results


@router.post("/decide")
def submit_decision(req: DecisionRequest, db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Records an analyst's decision (APPROVED or REJECTED) into the immutable audit trail
    and updates the incident status.
    """
    clean_decision = req.decision.strip().upper()
    if clean_decision not in ["APPROVED", "REJECTED"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Decision must be either 'APPROVED' or 'REJECTED'."
        )

    inc = db.query(Incident).filter(Incident.id == req.incident_id).first()
    if not inc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident '{req.incident_id}' not found."
        )

    # 1. Update incident status
    if clean_decision == "APPROVED":
        inc.status = "MITIGATED"
    else:
        inc.status = "REJECTED"

    # 2. Record immutable audit entry
    action_uid = f"ACT-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}-{secrets.token_hex(2)}"
    audit_entry = ActionAudit(
        action_id=action_uid,
        incident_id=inc.id,
        recommended_action=inc.recommended_action,
        decision=clean_decision,
        analyst_name=req.analyst_name or "Security Analyst",
        analyst_email=req.analyst_email or "analyst@sentra.ai",
        notes=req.notes or f"Action {clean_decision.lower()} by analyst."
    )
    db.add(audit_entry)
    db.commit()
    db.refresh(audit_entry)

    return {
        "status": "success",
        "action_id": audit_entry.action_id,
        "incident_id": inc.id,
        "new_incident_status": inc.status,
        "decision": audit_entry.decision,
        "analyst_name": audit_entry.analyst_name,
        "timestamp": audit_entry.timestamp.isoformat()
    }


@router.get("/audit-log")
def get_audit_log(db: Session = Depends(get_db)) -> List[Dict[str, Any]]:
    """Returns the complete immutable audit trail of analyst decisions."""
    logs = db.query(ActionAudit).order_by(ActionAudit.timestamp.desc()).all()
    results = []
    for log in logs:
        results.append({
            "action_id": log.action_id,
            "incident_id": log.incident_id,
            "recommended_action": log.recommended_action,
            "decision": log.decision,
            "analyst_name": log.analyst_name,
            "analyst_email": log.analyst_email,
            "notes": log.notes,
            "timestamp": log.timestamp.isoformat() if log.timestamp else None
        })
    return results
