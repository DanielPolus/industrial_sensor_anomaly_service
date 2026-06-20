from fastapi import APIRouter, HTTPException, status

from app.schemas.prediction import (
    SensorPredictionRequest,
    SensorPredictionResponse,
)
from app.services.prediction_service import predict_status


router = APIRouter(
    prefix="/predictions",
    tags=["Predictions"],
)


@router.post("/status", response_model=SensorPredictionResponse)
def predict_machine_status(
    request: SensorPredictionRequest,
) -> SensorPredictionResponse:
    try:
        result = predict_status(request)
        return SensorPredictionResponse(**result)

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