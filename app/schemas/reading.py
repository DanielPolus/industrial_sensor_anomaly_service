from datetime import datetime

from pydantic import BaseModel, Field
from typing import Optional

class SensorReadingCreate(BaseModel):
    machine_id: str = Field(..., examples=["MCH-001"])

    temperature_c: float
    vibration_mm_s: float
    pressure_bar: float
    current_a: float
    rpm: float
    voltage_v: float
    power_kw: float
    ambient_temp_c: float
    humidity_pct: float
    load_pct: float

    timestamp: Optional[datetime] = None

class ReadingPredictionResponse(BaseModel):
    reading_id: int
    prediction_id: int
    alert_id: Optional[int] = None

    machine_id: str
    predicted_status: str
    confidence: float
    class_probabilities: dict[str, float]
    is_anomaly: bool
    message: str

class SensorReadingResponse(BaseModel):
    id: int
    machine_id: str
    timestamp: datetime

    temperature_c: float
    vibration_mm_s: float
    pressure_bar: float
    current_a: float
    rpm: float
    voltage_v: float
    power_kw: float
    ambient_temp_c: float
    humidity_pct: float
    load_pct: float

    model_config = {
        "from_attributes": True,
    }
    