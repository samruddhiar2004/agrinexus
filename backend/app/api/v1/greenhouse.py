from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.greenhouse import Greenhouse
from app.schemas.greenhouse import GreenhouseCreate, GreenhouseUpdate, GreenhouseResponse

router = APIRouter(prefix="/greenhouses", tags=["Greenhouses"])


@router.get("", response_model=List[GreenhouseResponse])
def list_greenhouses(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Retrieve all monitored greenhouses."""
    return db.query(Greenhouse).offset(skip).limit(limit).all()


@router.post("", response_model=GreenhouseResponse, status_code=status.HTTP_201_CREATED)
def create_greenhouse(
    payload: GreenhouseCreate,
    db: Session = Depends(get_db)
):
    """Register a new greenhouse facility."""
    existing = db.query(Greenhouse).filter(Greenhouse.code == payload.code).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Greenhouse with code '{payload.code}' already exists."
        )

    gh = Greenhouse(**payload.model_dump())
    db.add(gh)
    db.commit()
    db.refresh(gh)
    return gh


@router.get("/{id_or_code}", response_model=GreenhouseResponse)
def get_greenhouse(
    id_or_code: str,
    db: Session = Depends(get_db)
):
    """Get a specific greenhouse by integer ID or alphanumeric code (e.g., 'GH-001')."""
    if id_or_code.isdigit():
        gh = db.query(Greenhouse).filter(Greenhouse.id == int(id_or_code)).first()
    else:
        gh = db.query(Greenhouse).filter(Greenhouse.code == id_or_code).first()

    if not gh:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Greenhouse '{id_or_code}' not found."
        )
    return gh


@router.put("/{id_or_code}", response_model=GreenhouseResponse)
def update_greenhouse(
    id_or_code: str,
    payload: GreenhouseUpdate,
    db: Session = Depends(get_db)
):
    """Update greenhouse microclimate thresholds or metadata."""
    if id_or_code.isdigit():
        gh = db.query(Greenhouse).filter(Greenhouse.id == int(id_or_code)).first()
    else:
        gh = db.query(Greenhouse).filter(Greenhouse.code == id_or_code).first()

    if not gh:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Greenhouse '{id_or_code}' not found."
        )

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(gh, field, value)

    db.commit()
    db.refresh(gh)
    return gh
