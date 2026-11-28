from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String(64), unique=True, index=True, nullable=False)
    name = Column(String(128), nullable=False)
    device_type = Column(String(64), nullable=False, default="MULTI_SENSOR")  # e.g. TEMPERATURE, SOIL, ENV
    greenhouse_id = Column(String(32), ForeignKey("greenhouses.code", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(32), default="online")  # online, offline, warning
    battery_level = Column(Float, default=100.0)
    firmware_version = Column(String(32), default="v1.2.0")
    last_seen = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    greenhouse = relationship("Greenhouse", back_populates="devices")
