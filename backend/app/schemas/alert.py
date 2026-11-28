from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class AlertResolveRequest(BaseModel):
    resolved_by: Optional[str] = Field("Operator", max_length=64)
    notes: Optional[str] = Field("Resolved after verification", max_length=255)


class AlertResponse(BaseModel):
    id: int
    alert_id: str
    greenhouse_id: str
    device_id: Optional[str] = None
    parameter: str
    current_value: float
    threshold_value: float
    condition: str
    severity: str
    status: str
    message: str
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
