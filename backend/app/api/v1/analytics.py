from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.analytics import GreenhouseSummary, AnalyticsTimeseriesPoint
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["Analytics & Insights"])


@router.get("/greenhouses", response_model=List[GreenhouseSummary])
def get_greenhouses_analytics(db: Session = Depends(get_db)):
    """Retrieve summarized microclimate status, device counts, and active alert loads for all greenhouses."""
    return AnalyticsService.get_greenhouses_summary(db)


@router.get("/timeseries", response_model=List[AnalyticsTimeseriesPoint])
def get_timeseries_analytics(
    greenhouse_id: str = Query("GH-001", description="Greenhouse code"),
    limit: int = Query(30, ge=5, le=150, description="Number of historical points"),
    db: Session = Depends(get_db)
):
    """Retrieve ordered multi-metric time series data specifically formatted for chart rendering."""
    return AnalyticsService.get_timeseries_analytics(db, greenhouse_id=greenhouse_id, limit=limit)
