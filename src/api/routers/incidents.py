"""
=============================================================================
SENTRA: Incident Management & Attack Graph API Router
=============================================================================
Provides:
  - GET /api/incidents: List all active multi-stage incidents from the database.
  - GET /api/incidents/{incident_id}: Get detailed incident metrics & SHAP attribution.
  - GET /api/incidents/{incident_id}/graph: Get interactive attack graph topology.
=============================================================================
"""

import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from src.api.database import get_db, Incident

router = APIRouter()


@router.get("/")
def list_incidents(db: Session = Depends(get_db)) -> List[Dict[str, Any]]:
    """Returns all active security incidents stored in the database."""
    incidents = db.query(Incident).order_by(Incident.created_at.desc()).all()
    results = []
    for inc in incidents:
        shap_data = []
        if inc.shap_features:
            try:
                shap_data = json.loads(inc.shap_features)
            except Exception:
                shap_data = []

        results.append({
            "id": inc.id,
            "title": inc.title,
            "severity": inc.severity,
            "attack_type": inc.attack_type,
            "source_ip": inc.source_ip,
            "destination_ip": inc.destination_ip,
            "event_count": inc.event_count,
            "status": inc.status,
            "mitre_technique": inc.mitre_technique,
            "recommended_action": inc.recommended_action,
            "shap_features": shap_data,
            "created_at": inc.created_at.isoformat() if inc.created_at else None
        })
    return results


@router.get("/{incident_id}")
def get_incident(incident_id: str, db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Returns full technical breakdown for a specific incident."""
    inc = db.query(Incident).filter(Incident.id == incident_id).first()
    if not inc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Incident '{incident_id}' not found."
        )

    shap_data = []
    if inc.shap_features:
        try:
            shap_data = json.loads(inc.shap_features)
        except Exception:
            shap_data = []

    return {
        "id": inc.id,
        "title": inc.title,
        "severity": inc.severity,
        "attack_type": inc.attack_type,
        "source_ip": inc.source_ip,
        "destination_ip": inc.destination_ip,
        "event_count": inc.event_count,
        "status": inc.status,
        "mitre_technique": inc.mitre_technique,
        "recommended_action": inc.recommended_action,
        "shap_features": shap_data,
        "created_at": inc.created_at.isoformat() if inc.created_at else None
    }


@router.get("/{incident_id}/graph")
def get_incident_graph(incident_id: str, db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Generates NetworkX-style attack graph topology for visual rendering."""
    inc = db.query(Incident).filter(Incident.id == incident_id).first()
    src_ip = inc.source_ip if inc else "172.16.0.1"
    dst_ip = inc.destination_ip if inc else "192.168.10.50"
    attack = inc.attack_type if inc else "ATTACK"

    return {
        "incident_id": incident_id,
        "nodes": [
            {"id": "node-src", "label": f"Attacker ({src_ip})", "type": "attacker", "color": "#ef4444"},
            {"id": "node-firewall", "label": "Edge Gateway (inetfw)", "type": "gateway", "color": "#3b82f6"},
            {"id": "node-target", "label": f"Target Host ({dst_ip})", "type": "target", "color": "#f59e0b"},
            {"id": "node-alert", "label": f"{attack} Signature (Suricata/DualEngine)", "type": "alert", "color": "#8b5cf6"}
        ],
        "edges": [
            {"source": "node-src", "target": "node-firewall", "label": "INBOUND_TRAFFIC"},
            {"source": "node-firewall", "target": "node-alert", "label": "TRIGGERED_NIDS"},
            {"source": "node-alert", "target": "node-target", "label": "TARGETED"}
        ]
    }
