from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.orm import relationship
from app.core.database import Base


class Greenhouse(Base):
    __tablename__ = "greenhouses"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(32), unique=True, index=True, nullable=False)
    name = Column(String(128), nullable=False)
    location_name = Column(String(128), default="Main Campus")
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    area_sqm = Column(Float, default=500.0)
    crop_type = Column(String(64), default="Tomatoes")

    # Target Microclimate Ranges
    target_temp_min = Column(Float, default=18.0)
    target_temp_max = Column(Float, default=28.0)
    target_humidity_min = Column(Float, default=50.0)
    target_humidity_max = Column(Float, default=75.0)
    target_soil_moisture_min = Column(Float, default=40.0)
    target_soil_moisture_max = Column(Float, default=70.0)

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    devices = relationship("Device", back_populates="greenhouse", cascade="all, delete-orphan")
    sensor_readings = relationship("SensorReading", back_populates="greenhouse", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="greenhouse", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="greenhouse", cascade="all, delete-orphan")
