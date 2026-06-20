from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import SensorReading
from app.schemas.reading import (
    ReadingPredictionResponse,
    SensorReadingCreate,
    SensorReadingResponse,
)
from app.services.reading_service import create_reading_with_prediction


router = APIRouter(
    prefix="/readings",
    tags=["Readings"],
)


@router.post(
    "",
    response_model=ReadingPredictionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_sensor_reading(
    request: SensorReadingCreate,
    db: Session = Depends(get_db),
) -> ReadingPredictionResponse:
    try:
        result = create_reading_with_prediction(db, request)
        return ReadingPredictionResponse(**result)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error),
        ) from error


@router.get("", response_model=list[SensorReadingResponse])
def list_readings(
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[SensorReading]:
    return (
        db.query(SensorReading)
        .order_by(SensorReading.timestamp.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


@router.get("/{reading_id}", response_model=SensorReadingResponse)
def get_reading(
    reading_id: int,
    db: Session = Depends(get_db),
) -> SensorReading:
    reading = (
        db.query(SensorReading)
        .filter(SensorReading.id == reading_id)
        .first()
    )

    if reading is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Reading not found: {reading_id}",
        )

    return reading
