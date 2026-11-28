import logging
from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.alert import Alert
from app.models.sensor_reading import SensorReading
from app.core.config import settings

logger = logging.getLogger("agrinexus.alerts")


class AlertService:
    @staticmethod
    def evaluate_reading(db: Session, reading: SensorReading) -> List[Alert]:
        """
        Evaluate sensor telemetry against agronomic thresholds and trigger alerts.
        Prevents duplicate active alerts for the same condition & greenhouse.
        """
        triggered_alerts: List[Alert] = []
        now = datetime.now(timezone.utc)

        # 1. Temperature checks
        if reading.temperature is not None:
            if reading.temperature < settings.TEMP_MIN_ALERT:
                AlertService._create_or_skip(
                    db=db,
                    greenhouse_id=reading.greenhouse_id,
                    device_id=reading.device_id,
                    parameter="temperature",
                    current_value=reading.temperature,
                    threshold_value=settings.TEMP_MIN_ALERT,
                    condition="low_temperature",
                    severity="WARNING",
                    message=f"Low temperature warning: {reading.temperature:.1f}°C is below minimum threshold of {settings.TEMP_MIN_ALERT}°C.",
                    triggered_alerts=triggered_alerts
                )
            elif reading.temperature > settings.TEMP_MAX_ALERT:
                AlertService._create_or_skip(
                    db=db,
                    greenhouse_id=reading.greenhouse_id,
                    device_id=reading.device_id,
                    parameter="temperature",
                    current_value=reading.temperature,
                    threshold_value=settings.TEMP_MAX_ALERT,
                    condition="high_temperature",
                    severity="CRITICAL",
                    message=f"Critical high temperature: {reading.temperature:.1f}°C exceeds safe upper limit of {settings.TEMP_MAX_ALERT}°C. Plant stress risk imminent.",
                    triggered_alerts=triggered_alerts
                )

        # 2. Humidity checks
        if reading.humidity is not None:
            if reading.humidity < settings.HUMIDITY_MIN_ALERT:
                AlertService._create_or_skip(
                    db=db,
                    greenhouse_id=reading.greenhouse_id,
                    device_id=reading.device_id,
                    parameter="humidity",
                    current_value=reading.humidity,
                    threshold_value=settings.HUMIDITY_MIN_ALERT,
                    condition="low_humidity",
                    severity="WARNING",
                    message=f"Low humidity warning: {reading.humidity:.1f}% is below minimum {settings.HUMIDITY_MIN_ALERT}%. Transpiration stress detected.",
                    triggered_alerts=triggered_alerts
                )
            elif reading.humidity > settings.HUMIDITY_MAX_ALERT:
                AlertService._create_or_skip(
                    db=db,
                    greenhouse_id=reading.greenhouse_id,
                    device_id=reading.device_id,
                    parameter="humidity",
                    current_value=reading.humidity,
                    threshold_value=settings.HUMIDITY_MAX_ALERT,
                    condition="high_humidity",
                    severity="WARNING",
                    message=f"High humidity alert: {reading.humidity:.1f}% exceeds {settings.HUMIDITY_MAX_ALERT}%. Fungal pathogen proliferation risk elevated.",
                    triggered_alerts=triggered_alerts
                )

        # 3. Soil Moisture checks
        if reading.soil_moisture is not None:
            if reading.soil_moisture < settings.SOIL_MOISTURE_MIN_ALERT:
                AlertService._create_or_skip(
                    db=db,
                    greenhouse_id=reading.greenhouse_id,
                    device_id=reading.device_id,
                    parameter="soil_moisture",
                    current_value=reading.soil_moisture,
                    threshold_value=settings.SOIL_MOISTURE_MIN_ALERT,
                    condition="low_moisture",
                    severity="WARNING",
                    message=f"Irrigation recommended: Soil moisture at {reading.soil_moisture:.1f}% is below minimum threshold of {settings.SOIL_MOISTURE_MIN_ALERT}%.",
                    triggered_alerts=triggered_alerts
                )
            elif reading.soil_moisture > settings.SOIL_MOISTURE_MAX_ALERT:
                AlertService._create_or_skip(
                    db=db,
                    greenhouse_id=reading.greenhouse_id,
                    device_id=reading.device_id,
                    parameter="soil_moisture",
                    current_value=reading.soil_moisture,
                    threshold_value=settings.SOIL_MOISTURE_MAX_ALERT,
                    condition="excess_moisture",
                    severity="WARNING",
                    message=f"Excess moisture warning: Soil moisture at {reading.soil_moisture:.1f}% exceeds {settings.SOIL_MOISTURE_MAX_ALERT}%. Root hypoxia risk.",
                    triggered_alerts=triggered_alerts
                )

        # 4. Soil pH checks
        if reading.soil_ph is not None:
            if reading.soil_ph < settings.SOIL_PH_MIN_ALERT:
                AlertService._create_or_skip(
                    db=db,
                    greenhouse_id=reading.greenhouse_id,
                    device_id=reading.device_id,
                    parameter="soil_ph",
                    current_value=reading.soil_ph,
                    threshold_value=settings.SOIL_PH_MIN_ALERT,
                    condition="acidic_soil",
                    severity="WARNING",
                    message=f"Acidic soil alert: pH {reading.soil_ph:.2f} is below optimal threshold of {settings.SOIL_PH_MIN_ALERT}. Nutrient lockout possible.",
                    triggered_alerts=triggered_alerts
                )
            elif reading.soil_ph > settings.SOIL_PH_MAX_ALERT:
                AlertService._create_or_skip(
                    db=db,
                    greenhouse_id=reading.greenhouse_id,
                    device_id=reading.device_id,
                    parameter="soil_ph",
                    current_value=reading.soil_ph,
                    threshold_value=settings.SOIL_PH_MAX_ALERT,
                    condition="alkaline_soil",
                    severity="WARNING",
                    message=f"Alkaline soil alert: pH {reading.soil_ph:.2f} exceeds {settings.SOIL_PH_MAX_ALERT}. Iron and micronutrient availability restricted.",
                    triggered_alerts=triggered_alerts
                )

        return triggered_alerts

    @staticmethod
    def _create_or_skip(
        db: Session,
        greenhouse_id: str,
        device_id: str,
        parameter: str,
        current_value: float,
        threshold_value: float,
        condition: str,
        severity: str,
        message: str,
        triggered_alerts: List[Alert]
    ) -> Optional[Alert]:
        """Check if an ACTIVE alert for this condition already exists. If not, create a new alert."""
        existing_active = (
            db.query(Alert)
            .filter(
                Alert.greenhouse_id == greenhouse_id,
                Alert.condition == condition,
                Alert.status == "ACTIVE"
            )
            .first()
        )
        if existing_active:
            # Update current value to keep alert fresh without spamming new rows
            existing_active.current_value = current_value
            db.add(existing_active)
            triggered_alerts.append(existing_active)
            return existing_active

        alert = Alert(
            greenhouse_id=greenhouse_id,
            device_id=device_id,
            parameter=parameter,
            current_value=current_value,
            threshold_value=threshold_value,
            condition=condition,
            severity=severity,
            status="ACTIVE",
            message=message
        )
        db.add(alert)
        triggered_alerts.append(alert)
        logger.info(f"Generated alert {condition} for greenhouse {greenhouse_id} ({severity})")
        return alert

    @staticmethod
    def resolve_alert(db: Session, alert_id: str, resolved_by: str = "Operator") -> Optional[Alert]:
        """Mark an alert as resolved."""
        alert = db.query(Alert).filter(Alert.alert_id == alert_id).first()
        if not alert:
            return None
        alert.status = "RESOLVED"
        alert.resolved_at = datetime.now(timezone.utc)
        alert.resolved_by = resolved_by
        db.commit()
        db.refresh(alert)
        return alert
