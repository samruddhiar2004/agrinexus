import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(String(64), unique=True, index=True, default=lambda: str(uuid.uuid4()))
    greenhouse_id = Column(String(32), ForeignKey("greenhouses.code", ondelete="CASCADE"), nullable=False, index=True)
    device_id = Column(String(64), nullable=True, index=True)
    parameter = Column(String(64), nullable=False)  # temperature, humidity, soil_moisture, soil_ph, ec
    current_value = Column(Float, nullable=False)
    threshold_value = Column(Float, nullable=False)
    condition = Column(String(64), nullable=False)  # low_temperature, high_temperature, etc.
    severity = Column(String(32), nullable=False, default="WARNING")  # INFO, WARNING, CRITICAL
    status = Column(String(32), nullable=False, default="ACTIVE", index=True)  # ACTIVE, RESOLVED, ACKNOWLEDGED
    message = Column(Text, nullable=False)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    resolved_by = Column(String(64), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)

    greenhouse = relationship("Greenhouse", back_populates="alerts")
