from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import MaintenanceAlert, PredictionResult, SensorReading
from app.schemas.dashboard import (
    DashboardSummaryResponse,
    LatestAlertSummary,
    LatestPredictionSummary,
)


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


@router.get("/summary", response_model=DashboardSummaryResponse)
def get_dashboard_summary(
    db: Session = Depends(get_db),
) -> DashboardSummaryResponse:
    total_readings = db.query(SensorReading).count()
    total_predictions = db.query(PredictionResult).count()
    total_alerts = db.query(MaintenanceAlert).count()

    open_alerts = (
        db.query(MaintenanceAlert)
        .filter(MaintenanceAlert.status == "open")
        .count()
    )

    resolved_alerts = (
        db.query(MaintenanceAlert)
        .filter(MaintenanceAlert.status == "resolved")
        .count()
    )

    critical_alerts = (
        db.query(MaintenanceAlert)
        .filter(MaintenanceAlert.severity == "critical")
        .count()
    )

    warning_alerts = (
        db.query(MaintenanceAlert)
        .filter(MaintenanceAlert.severity == "warning")
        .count()
    )

    latest_prediction = (
        db.query(PredictionResult)
        .order_by(PredictionResult.created_at.desc())
        .first()
    )

    latest_alert = (
        db.query(MaintenanceAlert)
        .order_by(MaintenanceAlert.created_at.desc())
        .first()
    )

    return DashboardSummaryResponse(
        total_readings=total_readings,
        total_predictions=total_predictions,
        total_alerts=total_alerts,
        open_alerts=open_alerts,
        resolved_alerts=resolved_alerts,
        critical_alerts=critical_alerts,
        warning_alerts=warning_alerts,
        latest_prediction=(
            LatestPredictionSummary.model_validate(
                latest_prediction,
                from_attributes=True,
            )
            if latest_prediction
            else None
        ),
        latest_alert=(
            LatestAlertSummary.model_validate(
                latest_alert,
                from_attributes=True,
            )
            if latest_alert
            else None
        ),
    )