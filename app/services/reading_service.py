from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.db.models import MaintenanceAlert, PredictionResult, SensorReading
from app.schemas.prediction import SensorPredictionRequest
from app.schemas.reading import SensorReadingCreate
from app.services.prediction_service import predict_status


def create_reading_with_prediction(
    db: Session,
    request: SensorReadingCreate,
) -> dict:
    timestamp = request.timestamp or datetime.now(timezone.utc)

    reading = SensorReading(
        machine_id=request.machine_id,
        timestamp=timestamp,
        temperature_c=request.temperature_c,
        vibration_mm_s=request.vibration_mm_s,
        pressure_bar=request.pressure_bar,
        current_a=request.current_a,
        rpm=request.rpm,
        voltage_v=request.voltage_v,
        power_kw=request.power_kw,
        ambient_temp_c=request.ambient_temp_c,
        humidity_pct=request.humidity_pct,
        load_pct=request.load_pct,
    )

    db.add(reading)
    db.flush()

    prediction_request = SensorPredictionRequest(
        machine_id=request.machine_id,
        temperature_c=request.temperature_c,
        vibration_mm_s=request.vibration_mm_s,
        pressure_bar=request.pressure_bar,
        current_a=request.current_a,
        rpm=request.rpm,
        voltage_v=request.voltage_v,
        power_kw=request.power_kw,
        ambient_temp_c=request.ambient_temp_c,
        humidity_pct=request.humidity_pct,
        load_pct=request.load_pct,
    )

    prediction = predict_status(prediction_request)

    prediction_result = PredictionResult(
        reading_id=reading.id,
        machine_id=request.machine_id,
        predicted_status=prediction["predicted_status"],
        confidence=prediction["confidence"],
        class_probabilities=prediction["class_probabilities"],
        is_anomaly=prediction["is_anomaly"],
        message=prediction["message"],
    )

    db.add(prediction_result)
    db.flush()

    alert = None

    if prediction["is_anomaly"]:
        alert = MaintenanceAlert(
            prediction_id=prediction_result.id,
            reading_id=reading.id,
            machine_id=request.machine_id,
            severity=prediction["predicted_status"],
            status="open",
            message=prediction["message"],
        )
        db.add(alert)
        db.flush()

    db.commit()

    return {
        "reading_id": reading.id,
        "prediction_id": prediction_result.id,
        "alert_id": alert.id if alert else None,
        **prediction,
    }