from pydantic import BaseModel, Field


class SensorPredictionRequest(BaseModel):
    machine_id: str = Field(..., examples=["MCH-001"])

    temperature_c: float = Field(..., examples=[78.5])
    vibration_mm_s: float = Field(..., examples=[4.2])
    pressure_bar: float = Field(..., examples=[5.1])
    current_a: float = Field(..., examples=[28.4])
    rpm: float = Field(..., examples=[1510.0])
    voltage_v: float = Field(..., examples=[400.0])
    power_kw: float = Field(..., examples=[19.5])
    ambient_temp_c: float = Field(..., examples=[24.0])
    humidity_pct: float = Field(..., examples=[55.0])
    load_pct: float = Field(..., examples=[82.0])


class SensorPredictionResponse(BaseModel):
    machine_id: str
    predicted_status: str
    confidence: float
    class_probabilities: dict[str, float]
    is_anomaly: bool
    message: str