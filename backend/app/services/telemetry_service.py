import json
import logging
from datetime import datetime, timezone, timedelta
from typing import List, Optional, Tuple, Dict, Any
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.greenhouse import Greenhouse
from app.models.device import Device
from app.models.sensor_reading import SensorReading
from app.schemas.telemetry import TelemetryPayload, TelemetryStatistics, MetricSummary
from app.services.alert_service import AlertService
from app.services.recommendation_service import RecommendationService

logger = logging.getLogger("agrinexus.telemetry")


class TelemetryService:
    @staticmethod
    def ingest_telemetry(db: Session, payload: TelemetryPayload) -> Tuple[SensorReading, int, int]:
        """
        Processes and stores an incoming telemetry packet from either Local or Azure IoT Hub pipelines.
        Auto-updates device last_seen status, checks physical anomalies, and runs alert/recommendation engines.
        """
        # 1. Ensure greenhouse exists (auto-create demo default if not registered)
        greenhouse = db.query(Greenhouse).filter(Greenhouse.code == payload.greenhouse_id).first()
        if not greenhouse:
            greenhouse = Greenhouse(
                code=payload.greenhouse_id,
                name=f"Greenhouse {payload.greenhouse_id}",
                crop_type="Mixed Crops",
                area_sqm=500.0
            )
            db.add(greenhouse)
            db.flush()

        # 2. Update device status and last_seen
        device = db.query(Device).filter(Device.device_id == payload.device_id).first()
        now = datetime.now(timezone.utc)
        if not device:
            device = Device(
                device_id=payload.device_id,
                name=f"Device {payload.device_id}",
                device_type="MULTI_SENSOR",
                greenhouse_id=payload.greenhouse_id,
                status="online",
                battery_level=98.5,
                last_seen=now
            )
            db.add(device)
        else:
            device.status = "online"
            device.last_seen = now
            db.add(device)

        # 3. Anomaly detection heuristics (physical limits check)
        is_anomaly = False
        anomaly_notes = []

        if payload.temperature is not None and (payload.temperature < -10.0 or payload.temperature > 65.0):
            is_anomaly = True
            anomaly_notes.append(f"Unrealistic temperature reading: {payload.temperature}°C")

        if payload.humidity is not None and (payload.humidity < 0.0 or payload.humidity > 100.0):
            is_anomaly = True
            anomaly_notes.append(f"Invalid humidity reading: {payload.humidity}%")

        if payload.soil_ph is not None and (payload.soil_ph < 1.0 or payload.soil_ph > 14.0):
            is_anomaly = True
            anomaly_notes.append(f"Out-of-range soil pH: {payload.soil_ph}")

        if payload.light_intensity is not None and payload.light_intensity < 0.0:
            is_anomaly = True
            anomaly_notes.append(f"Negative light lux: {payload.light_intensity}")

        # 4. Create and persist sensor reading
        reading = SensorReading(
            greenhouse_id=payload.greenhouse_id,
            device_id=payload.device_id,
            timestamp=payload.timestamp or now,
            temperature=payload.temperature,
            humidity=payload.humidity,
            soil_moisture=payload.soil_moisture,
            light_intensity=payload.light_intensity,
            soil_ph=payload.soil_ph,
            ec=payload.ec,
            is_anomaly=is_anomaly,
            anomaly_notes="; ".join(anomaly_notes) if anomaly_notes else None,
            raw_payload=json.dumps(payload.model_dump(mode="json"))
        )
        db.add(reading)
        db.flush()

        # 5. Evaluate Alerts & Recommendations
        alerts = AlertService.evaluate_reading(db, reading)
        recs = RecommendationService.evaluate_reading(db, reading)

        # 6. Evaluate Closed-Loop Actuator Automations
        try:
            from app.services.actuator_service import ActuatorService
            ActuatorService.evaluate_auto_rules(
                greenhouse_id=payload.greenhouse_id,
                temp=payload.temperature,
                humidity=payload.humidity,
                moisture=payload.soil_moisture,
                lux=payload.light_intensity
            )
        except Exception as act_err:
            logger.warning(f"Failed to evaluate actuator auto rules: {act_err}")

        db.commit()
        db.refresh(reading)

        # 7. Broadcast over WebSocket streaming channel
        try:
            import asyncio
            from app.api.v1.websocket import ws_manager
            ws_packet = {
                "type": "TELEMETRY_UPDATE",
                "greenhouse_id": reading.greenhouse_id,
                "device_id": reading.device_id,
                "timestamp": reading.timestamp.isoformat() if reading.timestamp else None,
                "temperature": reading.temperature,
                "humidity": reading.humidity,
                "soil_moisture": reading.soil_moisture,
                "light_intensity": reading.light_intensity,
                "soil_ph": reading.soil_ph,
                "ec": reading.ec,
                "is_anomaly": reading.is_anomaly
            }
            try:
                loop = asyncio.get_running_loop()
                loop.create_task(ws_manager.broadcast(reading.greenhouse_id, ws_packet))
            except RuntimeError:
                pass
        except Exception:
            pass

        return reading, len(alerts), len(recs)

    @staticmethod
    def get_latest_reading(
        db: Session,
        greenhouse_id: Optional[str] = None,
        device_id: Optional[str] = None
    ) -> Optional[SensorReading]:
        """Fetch the most recent telemetry observation."""
        query = db.query(SensorReading)
        if greenhouse_id:
            query = query.filter(SensorReading.greenhouse_id == greenhouse_id)
        if device_id:
            query = query.filter(SensorReading.device_id == device_id)
        return query.order_by(SensorReading.timestamp.desc()).first()

    @staticmethod
    def get_historical_readings(
        db: Session,
        greenhouse_id: Optional[str] = None,
        device_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[SensorReading]:
        """Retrieve paginated historical telemetry with optional temporal filtering."""
        query = db.query(SensorReading)
        if greenhouse_id:
            query = query.filter(SensorReading.greenhouse_id == greenhouse_id)
        if device_id:
            query = query.filter(SensorReading.device_id == device_id)
        if start_time:
            query = query.filter(SensorReading.timestamp >= start_time)
        if end_time:
            query = query.filter(SensorReading.timestamp <= end_time)

        return query.order_by(SensorReading.timestamp.asc()).offset(offset).limit(limit).all()

    @staticmethod
    def compute_statistics(
        db: Session,
        greenhouse_id: str,
        period_hours: int = 24
    ) -> TelemetryStatistics:
        """Compute aggregated statistics (min, max, avg, latest) over a sliding temporal window."""
        cutoff = datetime.now(timezone.utc) - timedelta(hours=period_hours)
        query = db.query(SensorReading).filter(
            SensorReading.greenhouse_id == greenhouse_id,
            SensorReading.timestamp >= cutoff
        )

        readings_count = query.count()
        latest = (
            db.query(SensorReading)
            .filter(SensorReading.greenhouse_id == greenhouse_id)
            .order_by(SensorReading.timestamp.desc())
            .first()
        )

        def get_metric_stats(column, latest_val):
            if readings_count == 0:
                return MetricSummary(min=None, max=None, avg=None, latest=latest_val)
            stats = (
                db.query(
                    func.min(column).label("min"),
                    func.max(column).label("max"),
                    func.avg(column).label("avg")
                )
                .filter(
                    SensorReading.greenhouse_id == greenhouse_id,
                    SensorReading.timestamp >= cutoff,
                    column.isnot(None)
                )
                .first()
            )
            return MetricSummary(
                min=round(stats.min, 2) if stats and stats.min is not None else None,
                max=round(stats.max, 2) if stats and stats.max is not None else None,
                avg=round(stats.avg, 2) if stats and stats.avg is not None else None,
                latest=round(latest_val, 2) if latest_val is not None else None
            )

        return TelemetryStatistics(
            greenhouse_id=greenhouse_id,
            period_hours=period_hours,
            readings_count=readings_count,
            temperature=get_metric_stats(SensorReading.temperature, latest.temperature if latest else None),
            humidity=get_metric_stats(SensorReading.humidity, latest.humidity if latest else None),
            soil_moisture=get_metric_stats(SensorReading.soil_moisture, latest.soil_moisture if latest else None),
            soil_ph=get_metric_stats(SensorReading.soil_ph, latest.soil_ph if latest else None),
            ec=get_metric_stats(SensorReading.ec, latest.ec if latest else None),
            light_intensity=get_metric_stats(SensorReading.light_intensity, latest.light_intensity if latest else None)
        )
