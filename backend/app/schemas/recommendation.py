from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class RecommendationResponse(BaseModel):
    id: int
    recommendation_id: str
    greenhouse_id: str
    category: str
    title: str
    detected_condition: str
    relevant_readings: str
    suggested_action: str
    severity: str
    priority: str
    is_applied: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
