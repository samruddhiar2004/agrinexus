from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.greenhouse import Greenhouse
from app.models.device import Device
from app.models.sensor_reading import SensorReading
from app.models.alert import Alert
from app.schemas.analytics import SystemStatusResponse, GreenhouseSummary, AnalyticsTimeseriesPoint
from app.core.config import settings
from app.utils.cache import cache


class AnalyticsService:
    @staticmethod
    def get_system_status(db: Session) -> SystemStatusResponse:
        """Get high-level operational health and inventory metrics."""
        cached = cache.get("system_status")
        if cached:
            return cached

        total_gh = db.query(Greenhouse).count()
        total_dev = db.query(Device).count()
        online_dev = db.query(Device).filter(Device.status == "online").count()
        active_alerts = db.query(Alert).filter(Alert.status == "ACTIVE").count()
        total_readings = db.query(SensorReading).count()

        result = SystemStatusResponse(
            status="healthy",
            version=settings.VERSION,
            environment=settings.ENVIRONMENT,
            ingestion_mode=settings.INGESTION_MODE,
            database_status="connected",
            total_greenhouses=total_gh,
            total_devices=total_dev,
            online_devices=online_dev,
            active_alerts=active_alerts,
            total_readings=total_readings
        )
        cache.set("system_status", result, ttl_seconds=3.0)
        return result

    @staticmethod
    def get_greenhouses_summary(db: Session) -> List[GreenhouseSummary]:
        """Get all greenhouses with their current microclimate status and alert load."""
        cached = cache.get("gh_summaries")
        if cached:
            return cached

        greenhouses = db.query(Greenhouse).all()
        summaries: List[GreenhouseSummary] = []

        for gh in greenhouses:
            devices_count = db.query(Device).filter(Device.greenhouse_id == gh.code).count()
            active_alerts = db.query(Alert).filter(
                Alert.greenhouse_id == gh.code,
                Alert.status == "ACTIVE"
            ).count()

            latest_reading = (
                db.query(SensorReading)
                .filter(SensorReading.greenhouse_id == gh.code)
                .order_by(SensorReading.timestamp.desc())
                .first()
            )

            status = "optimal"
            if active_alerts > 0:
                has_critical = db.query(Alert).filter(
                    Alert.greenhouse_id == gh.code,
                    Alert.status == "ACTIVE",
                    Alert.severity == "CRITICAL"
                ).count() > 0
                status = "critical" if has_critical else "warning"

            summaries.append(GreenhouseSummary(
                code=gh.code,
                name=gh.name,
                crop_type=gh.crop_type or "General",
                area_sqm=gh.area_sqm or 500.0,
                status=status,
                devices_count=devices_count,
                latest_temperature=latest_reading.temperature if latest_reading else None,
                latest_humidity=latest_reading.humidity if latest_reading else None,
                latest_soil_moisture=latest_reading.soil_moisture if latest_reading else None,
                active_alerts_count=active_alerts
            ))

        cache.set("gh_summaries", summaries, ttl_seconds=3.0)
        return summaries

    @staticmethod
    def get_timeseries_analytics(
        db: Session,
        greenhouse_id: str,
        limit: int = 50
    ) -> List[AnalyticsTimeseriesPoint]:
        """Fetch chronologically ordered points formatted for chart components."""
        readings = (
            db.query(SensorReading)
            .filter(SensorReading.greenhouse_id == greenhouse_id)
            .order_by(SensorReading.timestamp.desc())
            .limit(limit)
            .all()
        )
        # Reverse to get chronological order for line charts
        readings.reverse()

        points = []
        for r in readings:
            points.append(AnalyticsTimeseriesPoint(
                timestamp=r.timestamp.strftime("%H:%M:%S") if r.timestamp else "",
                temperature=r.temperature,
                humidity=r.humidity,
                soil_moisture=r.soil_moisture,
                light_intensity=r.light_intensity,
                soil_ph=r.soil_ph,
                ec=r.ec
            ))
        return points
