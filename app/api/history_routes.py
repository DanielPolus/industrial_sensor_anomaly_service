from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.db.database import get_db
from app.db.models import PredictionResult
from app.schemas.prediction_history import PredictionHistoryResponse


router = APIRouter(
    prefix="/predictions/history",
    tags=["Prediction History"],
)


@router.get("", response_model=list[PredictionHistoryResponse])
def list_prediction_history(
    machine_id: Optional[str] = None,
    status: Optional[str] = None,
    anomaly_only: bool = False,
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[PredictionResult]:
    query = db.query(PredictionResult)

    if machine_id:
        query = query.filter(PredictionResult.machine_id == machine_id)

    if status:
        query = query.filter(PredictionResult.predicted_status == status)

    if anomaly_only:
        query = query.filter(PredictionResult.is_anomaly.is_(True))

    return (
        query.order_by(PredictionResult.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
