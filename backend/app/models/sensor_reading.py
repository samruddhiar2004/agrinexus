import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, index=True)
    reading_id = Column(String(64), unique=True, index=True, default=lambda: str(uuid.uuid4()))
    greenhouse_id = Column(String(32), ForeignKey("greenhouses.code", ondelete="CASCADE"), nullable=False, index=True)
    device_id = Column(String(64), nullable=False, index=True)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True, default=lambda: datetime.now(timezone.utc))

    # Core Agronomic Metrics
    temperature = Column(Float, nullable=True)        # °C
    humidity = Column(Float, nullable=True)           # %
    soil_moisture = Column(Float, nullable=True)      # %
    light_intensity = Column(Float, nullable=True)    # Lux
    soil_ph = Column(Float, nullable=True)            # pH
    ec = Column(Float, nullable=True)                 # mS/cm

    # Anomaly tracking
    is_anomaly = Column(Boolean, default=False, index=True)
    anomaly_notes = Column(String(255), nullable=True)
    raw_payload = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    greenhouse = relationship("Greenhouse", back_populates="sensor_readings")
