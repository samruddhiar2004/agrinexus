from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, ConfigDict, field_validator


class TelemetryPayload(BaseModel):
    greenhouse_id: str = Field(..., min_length=2, max_length=32, description="Target greenhouse code, e.g. GH-001")
    device_id: str = Field(..., min_length=2, max_length=64, description="Transmitting device identifier, e.g. SOIL-001")
    temperature: Optional[float] = Field(None, ge=-30.0, le=75.0, description="Ambient air temperature in °C")
    humidity: Optional[float] = Field(None, ge=0.0, le=100.0, description="Relative air humidity in %")
    soil_moisture: Optional[float] = Field(None, ge=0.0, le=100.0, description="Volumetric soil moisture in %")
    light_intensity: Optional[float] = Field(None, ge=0.0, le=150000.0, description="Solar/LED illuminance in Lux")
    soil_ph: Optional[float] = Field(None, ge=0.0, le=14.0, description="Soil pH scale 0-14")
    ec: Optional[float] = Field(None, ge=0.0, le=15.0, description="Electrical conductivity in mS/cm")
    timestamp: Optional[datetime] = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Reading observation timestamp in UTC ISO format"
    )

    @field_validator("timestamp", mode="before")
    @classmethod
    def parse_timestamp(cls, v: Any) -> datetime:
        if v is None:
            return datetime.now(timezone.utc)
        if isinstance(v, str):
            try:
                # Handle ISO string with trailing Z or timezone offset
                clean_str = v.replace("Z", "+00:00")
                return datetime.fromisoformat(clean_str)
            except Exception:
                return datetime.now(timezone.utc)
        return v


class TelemetryResponse(BaseModel):
    id: int
    reading_id: str
    greenhouse_id: str
    device_id: str
    timestamp: datetime
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    soil_moisture: Optional[float] = None
    light_intensity: Optional[float] = None
    soil_ph: Optional[float] = None
    ec: Optional[float] = None
    is_anomaly: bool = False
    anomaly_notes: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TelemetryIngestionResult(BaseModel):
    status: str = "success"
    reading_id: str
    alerts_triggered: int = 0
    recommendations_triggered: int = 0
    message: str = "Telemetry recorded and evaluated successfully"


class MetricSummary(BaseModel):
    min: Optional[float] = None
    max: Optional[float] = None
    avg: Optional[float] = None
    latest: Optional[float] = None


class TelemetryStatistics(BaseModel):
    greenhouse_id: str
    period_hours: int
    readings_count: int
    temperature: MetricSummary
    humidity: MetricSummary
    soil_moisture: MetricSummary
    soil_ph: MetricSummary
    ec: MetricSummary
    light_intensity: MetricSummary
