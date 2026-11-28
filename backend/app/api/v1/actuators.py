from typing import Optional, Dict, Any
from fastapi import APIRouter, Depends, Query, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.sensor_reading import SensorReading
from app.models.greenhouse import Greenhouse
from app.services.actuator_service import ActuatorService
from app.services.agronomy_math import calculate_vpd, calculate_disease_risks, calculate_crop_growth_and_yield

router = APIRouter(prefix="/actuators", tags=["Actuators & Microclimate Control"])


class ModeUpdateRequest(BaseModel):
    greenhouse_id: str = "GH-001"
    mode: str = "AUTO"  # AUTO or MANUAL


class ToggleRequest(BaseModel):
    greenhouse_id: str = "GH-001"
    target_state: Optional[str] = None


@router.get("")
def list_actuators(greenhouse_id: str = Query("GH-001")):
    """Get all automated and manual microclimate actuators and current control mode."""
    return ActuatorService.get_actuators(greenhouse_id)


@router.post("/{actuator_id}/toggle")
def toggle_actuator(
    actuator_id: str,
    payload: ToggleRequest
):
    """Toggle or set state of an automated hardware actuator (e.g. Fans, Drip Solenoid, Foggers, Screens)."""
    try:
        updated = ActuatorService.toggle_actuator(
            greenhouse_id=payload.greenhouse_id,
            actuator_id=actuator_id,
            target_state=payload.target_state
        )
        return {"status": "success", "actuator": updated}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post("/mode")
def set_control_mode(payload: ModeUpdateRequest):
    """Switch greenhouse between autonomous (AUTO) and operator override (MANUAL) control mode."""
    try:
        new_mode = ActuatorService.set_control_mode(payload.greenhouse_id, payload.mode)
        return {"status": "success", "greenhouse_id": payload.greenhouse_id, "mode": new_mode}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/diagnostics/vpd-disease-risk")
def get_vpd_and_disease_diagnostics(
    greenhouse_id: str = Query("GH-001"),
    db: Session = Depends(get_db)
):
    """
    Get live Vapor Pressure Deficit (VPD) and 4-factor fungal/stress disease risk indexes
    computed from latest microclimate sensor readings.
    """
    latest = (
        db.query(SensorReading)
        .filter(SensorReading.greenhouse_id == greenhouse_id)
        .order_by(SensorReading.timestamp.desc())
        .first()
    )

    temp = latest.temperature if latest else 24.0
    hum = latest.humidity if latest else 65.0
    moist = latest.soil_moisture if latest else 55.0

    gh = db.query(Greenhouse).filter(Greenhouse.code == greenhouse_id).first()
    crop_type = gh.crop_type if gh and gh.crop_type else "Heirloom Tomatoes"
    area_sqm = gh.area_sqm if gh and gh.area_sqm else 1200.0

    vpd_info = calculate_vpd(temp, hum)
    disease_info = calculate_disease_risks(temp, hum, moist)
    crop_growth = calculate_crop_growth_and_yield(crop_type=crop_type, avg_temp=temp, area_sqm=area_sqm)

    return {
        "greenhouse_id": greenhouse_id,
        "latest_observation": {
            "temperature": temp,
            "humidity": hum,
            "soil_moisture": moist,
            "timestamp": latest.timestamp.isoformat() if latest and latest.timestamp else None
        },
        "vpd": vpd_info,
        "disease_risks": disease_info,
        "crop_growth_and_yield": crop_growth
    }


@router.get("/forecast/{greenhouse_id}")
def get_crop_forecast(
    greenhouse_id: str = "GH-001",
    db: Session = Depends(get_db)
):
    """
    Dedicated endpoint for Crop Phenology and Harvest Projections using GDD & agronomic models.
    """
    latest = (
        db.query(SensorReading)
        .filter(SensorReading.greenhouse_id == greenhouse_id)
        .order_by(SensorReading.timestamp.desc())
        .first()
    )
    temp = latest.temperature if latest else 24.0

    gh = db.query(Greenhouse).filter(Greenhouse.code == greenhouse_id).first()
    crop_type = gh.crop_type if gh and gh.crop_type else "Heirloom Tomatoes"
    area_sqm = gh.area_sqm if gh and gh.area_sqm else 1200.0

    return calculate_crop_growth_and_yield(crop_type=crop_type, avg_temp=temp, area_sqm=area_sqm)
