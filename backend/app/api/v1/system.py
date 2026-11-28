from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.analytics import SystemStatusResponse
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/system", tags=["System Status"])


@router.get("/status", response_model=SystemStatusResponse)
def get_system_status(db: Session = Depends(get_db)):
    """Retrieve runtime diagnostics, device operational statuses, and database connectivity."""
    return AnalyticsService.get_system_status(db)
