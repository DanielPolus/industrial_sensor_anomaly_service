from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class LatestPredictionSummary(BaseModel):
    id: int
    machine_id: str
    predicted_status: str
    confidence: float
    is_anomaly: bool
    created_at: datetime


class LatestAlertSummary(BaseModel):
    id: int
    machine_id: str
    severity: str
    status: str
    message: str
    created_at: datetime


class DashboardSummaryResponse(BaseModel):
    total_readings: int
    total_predictions: int
    total_alerts: int

    open_alerts: int
    resolved_alerts: int

    critical_alerts: int
    warning_alerts: int

    latest_prediction: Optional[LatestPredictionSummary] = None
    latest_alert: Optional[LatestAlertSummary] = None