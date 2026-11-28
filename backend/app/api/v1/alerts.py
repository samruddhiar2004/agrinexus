from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.alert import Alert
from app.schemas.alert import AlertResponse, AlertResolveRequest
from app.services.alert_service import AlertService

router = APIRouter(prefix="/alerts", tags=["Alerts & Notifications"])


@router.get("", response_model=List[AlertResponse])
def list_alerts(
    greenhouse_id: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    severity: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db)
):
    """List historical and active alerts with optional filters."""
    query = db.query(Alert)
    if greenhouse_id:
        query = query.filter(Alert.greenhouse_id == greenhouse_id)
    if status_filter:
        query = query.filter(Alert.status == status_filter)
    if severity:
        query = query.filter(Alert.severity == severity)
    return query.order_by(Alert.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/active", response_model=List[AlertResponse])
def get_active_alerts(
    greenhouse_id: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Retrieve all unresolved active alerts requiring agronomist or operator attention."""
    query = db.query(Alert).filter(Alert.status == "ACTIVE")
    if greenhouse_id:
        query = query.filter(Alert.greenhouse_id == greenhouse_id)
    return query.order_by(Alert.created_at.desc()).all()


@router.patch("/{alert_id_or_num}/resolve", response_model=AlertResponse)
def resolve_alert(
    alert_id_or_num: str,
    payload: AlertResolveRequest = AlertResolveRequest(),
    db: Session = Depends(get_db)
):
    """Mark an active alert as resolved by an operator."""
    alert = None
    if alert_id_or_num.isdigit():
        alert = db.query(Alert).filter(Alert.id == int(alert_id_or_num)).first()
    else:
        alert = db.query(Alert).filter(Alert.alert_id == alert_id_or_num).first()

    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Alert '{alert_id_or_num}' not found."
        )

    resolved_alert = AlertService.resolve_alert(
        db,
        alert_id=alert.alert_id,
        resolved_by=payload.resolved_by or "Operator"
    )
    return resolved_alert
