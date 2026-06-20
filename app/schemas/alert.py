from datetime import datetime

from pydantic import BaseModel


class MaintenanceAlertResponse(BaseModel):
    id: int
    prediction_id: int
    reading_id: int
    machine_id: str

    severity: str
    status: str
    message: str
    created_at: datetime

    model_config = {
        "from_attributes": True,
    }
