from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.device import Device
from app.models.greenhouse import Greenhouse
from app.schemas.device import DeviceCreate, DeviceResponse

router = APIRouter(prefix="/devices", tags=["IoT Devices"])


@router.get("", response_model=List[DeviceResponse])
def list_devices(
    greenhouse_id: Optional[str] = Query(None, description="Filter by greenhouse code, e.g. GH-001"),
    status_filter: Optional[str] = Query(None, alias="status"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Retrieve all registered IoT sensor devices with operational status."""
    query = db.query(Device)
    if greenhouse_id:
        query = query.filter(Device.greenhouse_id == greenhouse_id)
    if status_filter:
        query = query.filter(Device.status == status_filter)
    return query.offset(skip).limit(limit).all()


@router.post("", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
def register_device(
    payload: DeviceCreate,
    db: Session = Depends(get_db)
):
    """Register a new IoT sensor hardware node."""
    existing = db.query(Device).filter(Device.device_id == payload.device_id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Device with ID '{payload.device_id}' already registered."
        )

    # Validate greenhouse existence
    gh = db.query(Greenhouse).filter(Greenhouse.code == payload.greenhouse_id).first()
    if not gh:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Target greenhouse '{payload.greenhouse_id}' does not exist."
        )

    device = Device(**payload.model_dump())
    db.add(device)
    db.commit()
    db.refresh(device)
    return device


@router.get("/{id_or_device_id}", response_model=DeviceResponse)
def get_device(
    id_or_device_id: str,
    db: Session = Depends(get_db)
):
    """Retrieve device by integer ID or unique hardware device ID (e.g., 'SOIL-001')."""
    if id_or_device_id.isdigit():
        dev = db.query(Device).filter(Device.id == int(id_or_device_id)).first()
    else:
        dev = db.query(Device).filter(Device.device_id == id_or_device_id).first()

    if not dev:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device '{id_or_device_id}' not found."
        )
    return dev
