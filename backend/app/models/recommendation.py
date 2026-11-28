import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    recommendation_id = Column(String(64), unique=True, index=True, default=lambda: str(uuid.uuid4()))
    greenhouse_id = Column(String(32), ForeignKey("greenhouses.code", ondelete="CASCADE"), nullable=False, index=True)
    category = Column(String(64), nullable=False)  # IRRIGATION, VENTILATION, CLIMATE, SOIL_MANAGEMENT
    title = Column(String(128), nullable=False)
    detected_condition = Column(String(128), nullable=False)
    relevant_readings = Column(Text, nullable=False)  # e.g. "soil_moisture=21.4%, temp=29.1°C"
    suggested_action = Column(Text, nullable=False)
    severity = Column(String(32), default="INFO")     # INFO, WARNING, CRITICAL
    priority = Column(String(32), default="MEDIUM")   # LOW, MEDIUM, HIGH, CRITICAL
    is_applied = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)

    greenhouse = relationship("Greenhouse", back_populates="recommendations")
