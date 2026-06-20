from datetime import datetime

from pydantic import BaseModel


class PredictionHistoryResponse(BaseModel):
    id: int
    reading_id: int
    machine_id: str

    predicted_status: str
    confidence: float
    class_probabilities: dict[str, float]
    is_anomaly: bool
    message: str
    created_at: datetime

    model_config = {
        "from_attributes": True,
    }
    