from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.recommendation import Recommendation
from app.schemas.recommendation import RecommendationResponse

router = APIRouter(prefix="/recommendations", tags=["Agronomic Recommendations"])


@router.get("", response_model=List[RecommendationResponse])
def list_recommendations(
    greenhouse_id: Optional[str] = Query(None, description="Filter by greenhouse code"),
    category: Optional[str] = Query(None, description="Filter by category: IRRIGATION, VENTILATION, CLIMATE, SOIL_MANAGEMENT"),
    is_applied: Optional[bool] = Query(None, description="Filter by applied status"),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Retrieve expert rule-based recommendations for irrigation, ventilation, and climate adjustments.
    Explains the detected condition, relevant sensor readings, and suggested agricultural actions.
    """
    query = db.query(Recommendation)
    if greenhouse_id:
        query = query.filter(Recommendation.greenhouse_id == greenhouse_id)
    if category:
        query = query.filter(Recommendation.category == category)
    if is_applied is not None:
        query = query.filter(Recommendation.is_applied == is_applied)

    return query.order_by(Recommendation.created_at.desc()).limit(limit).all()
