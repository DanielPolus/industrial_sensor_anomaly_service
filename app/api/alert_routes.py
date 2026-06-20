from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import MaintenanceAlert
from app.schemas.alert import MaintenanceAlertResponse
from typing import Optional



router = APIRouter(
    prefix="/alerts",
    tags=["Maintenance Alerts"],
)


@router.get("", response_model=list[MaintenanceAlertResponse])
def list_alerts(
    machine_id: Optional[str]  = None,
    severity: Optional[str] = None,
    alert_status: Optional[str] = Query(default=None, alias="status"),
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[MaintenanceAlert]:
    query = db.query(MaintenanceAlert)

    if machine_id:
        query = query.filter(MaintenanceAlert.machine_id == machine_id)

    if severity:
        query = query.filter(MaintenanceAlert.severity == severity)

    if alert_status:
        query = query.filter(MaintenanceAlert.status == alert_status)

    return (
        query.order_by(MaintenanceAlert.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


@router.get("/{alert_id}", response_model=MaintenanceAlertResponse)
def get_alert(
    alert_id: int,
    db: Session = Depends(get_db),
) -> MaintenanceAlert:
    alert = (
        db.query(MaintenanceAlert)
        .filter(MaintenanceAlert.id == alert_id)
        .first()
    )

    if alert is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Alert not found: {alert_id}",
        )

    return alert


@router.patch("/{alert_id}/resolve", response_model=MaintenanceAlertResponse)
def resolve_alert(
    alert_id: int,
    db: Session = Depends(get_db),
) -> MaintenanceAlert:
    alert = (
        db.query(MaintenanceAlert)
        .filter(MaintenanceAlert.id == alert_id)
        .first()
    )

    if alert is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Alert not found: {alert_id}",
        )

    if alert.status == "resolved":
        return alert

    alert.status = "resolved"
    db.commit()
    db.refresh(alert)

    return alert
