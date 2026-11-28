from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class GreenhouseBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=128, description="Human readable greenhouse name")
    code: str = Field(..., min_length=2, max_length=32, description="Unique greenhouse code, e.g. GH-001")
    location_name: Optional[str] = Field("Main Campus", max_length=128)
    latitude: Optional[float] = Field(None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(None, ge=-180.0, le=180.0)
    area_sqm: Optional[float] = Field(500.0, ge=1.0)
    crop_type: Optional[str] = Field("Tomatoes", max_length=64)
    target_temp_min: Optional[float] = Field(18.0, ge=-20.0, le=60.0)
    target_temp_max: Optional[float] = Field(28.0, ge=-20.0, le=60.0)
    target_humidity_min: Optional[float] = Field(50.0, ge=0.0, le=100.0)
    target_humidity_max: Optional[float] = Field(75.0, ge=0.0, le=100.0)
    target_soil_moisture_min: Optional[float] = Field(40.0, ge=0.0, le=100.0)
    target_soil_moisture_max: Optional[float] = Field(70.0, ge=0.0, le=100.0)


class GreenhouseCreate(GreenhouseBase):
    pass


class GreenhouseUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=128)
    location_name: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    area_sqm: Optional[float] = None
    crop_type: Optional[str] = None
    target_temp_min: Optional[float] = None
    target_temp_max: Optional[float] = None
    target_humidity_min: Optional[float] = None
    target_humidity_max: Optional[float] = None
    target_soil_moisture_min: Optional[float] = None
    target_soil_moisture_max: Optional[float] = None


class GreenhouseResponse(GreenhouseBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
