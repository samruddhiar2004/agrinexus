from typing import List, Optional, Dict, Any
from pydantic import BaseModel


class SystemStatusResponse(BaseModel):
    status: str = "healthy"
    version: str
    environment: str
    ingestion_mode: str
    database_status: str
    total_greenhouses: int
    total_devices: int
    online_devices: int
    active_alerts: int
    total_readings: int


class GreenhouseSummary(BaseModel):
    code: str
    name: str
    crop_type: str
    area_sqm: float
    status: str
    devices_count: int
    latest_temperature: Optional[float] = None
    latest_humidity: Optional[float] = None
    latest_soil_moisture: Optional[float] = None
    active_alerts_count: int = 0


class AnalyticsTimeseriesPoint(BaseModel):
    timestamp: str
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    soil_moisture: Optional[float] = None
    light_intensity: Optional[float] = None
    soil_ph: Optional[float] = None
    ec: Optional[float] = None
