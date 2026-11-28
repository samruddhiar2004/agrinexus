import logging
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.recommendation import Recommendation
from app.models.sensor_reading import SensorReading

logger = logging.getLogger("agrinexus.recommendations")


class RecommendationService:
    @staticmethod
    def evaluate_reading(db: Session, reading: SensorReading) -> List[Recommendation]:
        """
        Evaluate agronomic parameters and generate decision-support recommendations.
        Avoids duplicate unapplied recommendations for the same condition.
        """
        recs: List[Recommendation] = []

        # 1. Soil Moisture Recommendation
        if reading.soil_moisture is not None and reading.soil_moisture < 25.0:
            RecommendationService._create_or_skip(
                db=db,
                greenhouse_id=reading.greenhouse_id,
                category="IRRIGATION",
                title="Immediate Drip Irrigation Cycle Recommended",
                detected_condition=f"Critical Low Soil Moisture ({reading.soil_moisture:.1f}%)",
                relevant_readings=f"soil_moisture={reading.soil_moisture:.1f}%, temp={reading.temperature or 0.0:.1f}°C",
                suggested_action=(
                    "Activate zone drip irrigation for 25 minutes. Inspect emitter pressure and soil absorption depth. "
                    "Recheck soil moisture 45 minutes post-irrigation."
                ),
                severity="WARNING",
                priority="HIGH",
                recs=recs
            )
        elif reading.soil_moisture is not None and reading.soil_moisture > 85.0:
            RecommendationService._create_or_skip(
                db=db,
                greenhouse_id=reading.greenhouse_id,
                category="IRRIGATION",
                title="Saturated Soil Warning — Suspend Irrigation",
                detected_condition=f"Excessive Soil Moisture ({reading.soil_moisture:.1f}%)",
                relevant_readings=f"soil_moisture={reading.soil_moisture:.1f}%",
                suggested_action=(
                    "Halt automated irrigation schedules. Clear drainage trenches and inspect substrates for waterlogging "
                    "to prevent anaerobic root rot."
                ),
                severity="WARNING",
                priority="MEDIUM",
                recs=recs
            )

        # 2. Temperature Recommendation
        if reading.temperature is not None and reading.temperature > 35.0:
            RecommendationService._create_or_skip(
                db=db,
                greenhouse_id=reading.greenhouse_id,
                category="VENTILATION",
                title="Greenhouse Heat Stress Mitigation",
                detected_condition=f"Extreme Air Temperature ({reading.temperature:.1f}°C)",
                relevant_readings=f"temperature={reading.temperature:.1f}°C, humidity={reading.humidity or 0.0:.1f}%",
                suggested_action=(
                    "Deploy automated thermal shade screens (50-70% block). Engage continuous exhaust fans and evaporative "
                    "cooling pads. Ensure misting nozzles are operational."
                ),
                severity="CRITICAL",
                priority="CRITICAL",
                recs=recs
            )
        elif reading.temperature is not None and reading.temperature < 15.0:
            RecommendationService._create_or_skip(
                db=db,
                greenhouse_id=reading.greenhouse_id,
                category="CLIMATE",
                title="Low Ambient Temperature — Engage Heating",
                detected_condition=f"Low Air Temperature ({reading.temperature:.1f}°C)",
                relevant_readings=f"temperature={reading.temperature:.1f}°C",
                suggested_action=(
                    "Activate greenhouse heating systems or close automated roof louvers to conserve daytime radiant heat. "
                    "Protect cold-sensitive seedlings."
                ),
                severity="WARNING",
                priority="MEDIUM",
                recs=recs
            )

        # 3. Humidity Recommendation
        if reading.humidity is not None and reading.humidity > 85.0:
            RecommendationService._create_or_skip(
                db=db,
                greenhouse_id=reading.greenhouse_id,
                category="VENTILATION",
                title="Pathogen Risk Protocol — Humidity Reduction",
                detected_condition=f"Elevated Microclimate Humidity ({reading.humidity:.1f}%)",
                relevant_readings=f"humidity={reading.humidity:.1f}%, temp={reading.temperature or 0.0:.1f}°C",
                suggested_action=(
                    "Initiate cyclic purge ventilation. Increase airflow across the canopy to reduce condensation on foliage, "
                    "reducing risks of Botrytis cinerea and powdery mildew."
                ),
                severity="WARNING",
                priority="HIGH",
                recs=recs
            )

        # 4. Soil pH Recommendation
        if reading.soil_ph is not None and reading.soil_ph < 5.5:
            RecommendationService._create_or_skip(
                db=db,
                greenhouse_id=reading.greenhouse_id,
                category="SOIL_MANAGEMENT",
                title="Soil Acidity Corrective Action",
                detected_condition=f"Sub-optimal Soil pH ({reading.soil_ph:.2f})",
                relevant_readings=f"soil_ph={reading.soil_ph:.2f}, ec={reading.ec or 0.0:.2f} mS/cm",
                suggested_action=(
                    "Perform laboratory soil assay. Prepare agricultural lime (calcium carbonate) or potassium carbonate application "
                    "in irrigation lines to buffer rootzone pH towards 6.0-6.8."
                ),
                severity="WARNING",
                priority="MEDIUM",
                recs=recs
            )
        elif reading.soil_ph is not None and reading.soil_ph > 7.5:
            RecommendationService._create_or_skip(
                db=db,
                greenhouse_id=reading.greenhouse_id,
                category="SOIL_MANAGEMENT",
                title="Alkaline Substrate Buffer Recommendation",
                detected_condition=f"Elevated Soil pH ({reading.soil_ph:.2f})",
                relevant_readings=f"soil_ph={reading.soil_ph:.2f}",
                suggested_action=(
                    "Apply mildly acidified fertigation (phosphoric or nitric acid dosed appropriately) and iron chelates (Fe-EDDHA) "
                    "to prevent chlorosis."
                ),
                severity="WARNING",
                priority="LOW",
                recs=recs
            )

        return recs

    @staticmethod
    def _create_or_skip(
        db: Session,
        greenhouse_id: str,
        category: str,
        title: str,
        detected_condition: str,
        relevant_readings: str,
        suggested_action: str,
        severity: str,
        priority: str,
        recs: List[Recommendation]
    ) -> Optional[Recommendation]:
        """Prevent spamming multiple unapplied recommendations for the exact same condition."""
        existing = (
            db.query(Recommendation)
            .filter(
                Recommendation.greenhouse_id == greenhouse_id,
                Recommendation.category == category,
                Recommendation.is_applied == False  # noqa: E712
            )
            .order_by(Recommendation.created_at.desc())
            .first()
        )
        if existing and existing.title == title:
            # Refresh the readings string and timestamp context without spamming new rows
            existing.relevant_readings = relevant_readings
            db.add(existing)
            recs.append(existing)
            return existing

        rec = Recommendation(
            greenhouse_id=greenhouse_id,
            category=category,
            title=title,
            detected_condition=detected_condition,
            relevant_readings=relevant_readings,
            suggested_action=suggested_action,
            severity=severity,
            priority=priority,
            is_applied=False
        )
        db.add(rec)
        recs.append(rec)
        logger.info(f"Generated recommendation '{title}' for greenhouse {greenhouse_id}")
        return rec
