from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import SensorReading
from app.schemas.reading import SensorReadingResponse
from app.services.prediction_service import (
    get_machine_metadata,
    load_machine_metadata,
)


router = APIRouter(
    prefix="/machines",
    tags=["Machines"],
)


@router.get("")
def list_machines() -> list[dict]:
    metadata_df = load_machine_metadata()
    return metadata_df.to_dict(orient="records")


@router.get("/{machine_id}")
def get_machine(machine_id: str) -> dict:
    try:
        return get_machine_metadata(machine_id)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error


@router.get("/{machine_id}/readings", response_model=list[SensorReadingResponse])
def list_machine_readings(
    machine_id: str,
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[SensorReading]:
    try:
        get_machine_metadata(machine_id)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    return (
        db.query(SensorReading)
        .filter(SensorReading.machine_id == machine_id)
        .order_by(SensorReading.timestamp.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
