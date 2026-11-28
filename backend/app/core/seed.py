import logging
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.greenhouse import Greenhouse
from app.models.device import Device

logger = logging.getLogger("agrinexus.seed")


def seed_initial_data(db: Session) -> None:
    """Populate default demonstration greenhouses and IoT hardware nodes if empty."""
    if db.query(Greenhouse).count() > 0:
        return

    logger.info("Database is empty. Seeding initial greenhouses and virtual sensor devices...")

    # Primary demonstration greenhouse GH-001
    gh1 = Greenhouse(
        code="GH-001",
        name="Alpha High-Tech Solanaceae Zone",
        location_name="North Sector Experimental Complex",
        latitude=34.0522,
        longitude=-118.2437,
        area_sqm=1200.0,
        crop_type="Heirloom Tomatoes",
        target_temp_min=18.0,
        target_temp_max=28.0,
        target_humidity_min=50.0,
        target_humidity_max=75.0,
        target_soil_moisture_min=40.0,
        target_soil_moisture_max=70.0
    )

    # Secondary demonstration greenhouse GH-002
    gh2 = Greenhouse(
        code="GH-002",
        name="Beta Hydroponic Microgreen Facility",
        location_name="South Sector Research Unit",
        latitude=34.0535,
        longitude=-118.2450,
        area_sqm=800.0,
        crop_type="Sweet Peppers & Leafy Greens",
        target_temp_min=20.0,
        target_temp_max=27.0,
        target_humidity_min=55.0,
        target_humidity_max=70.0,
        target_soil_moisture_min=45.0,
        target_soil_moisture_max=65.0
    )

    db.add_all([gh1, gh2])
    db.commit()

    now = datetime.now(timezone.utc)
    devices = [
        Device(
            device_id="TEMP-001",
            name="Canopy Air Temp & RH Sensor",
            device_type="TEMPERATURE",
            greenhouse_id="GH-001",
            status="online",
            battery_level=96.0,
            firmware_version="v2.1.0",
            last_seen=now
        ),
        Device(
            device_id="SOIL-001",
            name="Substrate Moisture & EC Probe",
            device_type="SOIL",
            greenhouse_id="GH-001",
            status="online",
            battery_level=92.5,
            firmware_version="v1.8.4",
            last_seen=now
        ),
        Device(
            device_id="ENV-001",
            name="Optical PAR & Multi-Environment Station",
            device_type="ENVIRONMENTAL",
            greenhouse_id="GH-001",
            status="online",
            battery_level=99.0,
            firmware_version="v2.0.1",
            last_seen=now
        ),
        Device(
            device_id="TEMP-002",
            name="Zone 2 Ambient Climate Monitor",
            device_type="TEMPERATURE",
            greenhouse_id="GH-002",
            status="online",
            battery_level=88.0,
            firmware_version="v2.1.0",
            last_seen=now
        ),
        Device(
            device_id="SOIL-002",
            name="Hydroponic Rootzone Probe",
            device_type="SOIL",
            greenhouse_id="GH-002",
            status="online",
            battery_level=94.0,
            firmware_version="v1.8.4",
            last_seen=now
        )
    ]
    db.add_all(devices)
    db.commit()
    logger.info("Default demonstration entities seeded successfully.")
