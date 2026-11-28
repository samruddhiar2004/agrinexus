from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class DeviceBase(BaseModel):
    device_id: str = Field(..., min_length=2, max_length=64, description="Unique hardware identifier, e.g. TEMP-001")
    name: str = Field(..., min_length=2, max_length=128)
    device_type: str = Field("MULTI_SENSOR", max_length=64)
    greenhouse_id: str = Field(..., max_length=32, description="Target greenhouse code, e.g. GH-001")
    status: Optional[str] = Field("online", max_length=32)
    battery_level: Optional[float] = Field(100.0, ge=0.0, le=100.0)
    firmware_version: Optional[str] = Field("v1.2.0", max_length=32)


class DeviceCreate(DeviceBase):
    pass


class DeviceResponse(DeviceBase):
    id: int
    last_seen: Optional[datetime] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
